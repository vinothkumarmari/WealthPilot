"""
Shared Google Gemini client.

* The API key goes in the x-goog-api-key header, never the URL, so it can't
  leak through error messages or logs.
* Google retires model versions every few months (gemini-2.0-flash was shut
  down on 1 June 2026), so the model isn't hard-coded: set GEMINI_MODEL to pin
  one, otherwise the newest stable "gemini-X.Y-flash" model is picked from
  the ListModels API and re-picked automatically if it starts returning 404.
"""
import json
import logging
import os
import re
import threading

import requests

log = logging.getLogger(__name__)

API_BASE = 'https://generativelanguage.googleapis.com/v1beta'
FALLBACK_MODEL = 'gemini-flash-latest'
_STABLE_FLASH = re.compile(r'^models/(gemini-(\d+(?:\.\d+)*)-flash)$')

_model_cache = {'name': None}
_model_lock = threading.Lock()


class GeminiError(Exception):
    """A Gemini call failed. The message is safe to show users (no key, no URL)."""


def _config(name, default=''):
    try:
        from flask import current_app
        return current_app.config.get(name) or os.environ.get(name, default)
    except (ImportError, RuntimeError):  # no Flask, or outside an app context
        return os.environ.get(name, default)


def api_key():
    return _config('GEMINI_API_KEY')


def pick_model(models):
    """Newest stable 'gemini-X.Y-flash' model that supports generateContent, or None.

    `models` is the 'models' list from the ListModels API.
    """
    best = None
    for m in models or []:
        match = _STABLE_FLASH.match(m.get('name', ''))
        if not match or 'generateContent' not in m.get('supportedGenerationMethods', []):
            continue
        version = tuple(int(p) for p in match.group(2).split('.'))
        if best is None or version > best[0]:
            best = (version, match.group(1))
    return best[1] if best else None


def _discover_model(key):
    try:
        resp = requests.get(f'{API_BASE}/models', params={'pageSize': 1000},
                            headers={'x-goog-api-key': key}, timeout=10)
        resp.raise_for_status()
        return pick_model(resp.json().get('models', []))
    except Exception as e:
        log.warning('Gemini model discovery failed: %s', type(e).__name__)
        return None


def current_model(key, refresh=False):
    pinned = _config('GEMINI_MODEL')
    if pinned:
        return pinned
    with _model_lock:
        if refresh or not _model_cache['name']:
            _model_cache['name'] = _discover_model(key) or FALLBACK_MODEL
            log.info('Gemini model selected: %s', _model_cache['name'])
        return _model_cache['name']


def generate_json(prompt, temperature=0.2, max_tokens=1024, timeout=30):
    """Send a prompt and return the parsed JSON reply.

    Raises GeminiError with a user-safe message on any failure.
    """
    key = api_key()
    if not key:
        raise GeminiError('AI is not configured.')

    body = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {
            'temperature': temperature,
            'maxOutputTokens': max_tokens,
            'responseMimeType': 'application/json',
        },
    }
    model = current_model(key)
    for attempt in range(2):
        try:
            resp = requests.post(f'{API_BASE}/models/{model}:generateContent', json=body,
                                 headers={'x-goog-api-key': key}, timeout=timeout)
        except requests.RequestException as e:
            log.warning('Gemini request failed: %s', type(e).__name__)
            raise GeminiError('AI service is not reachable right now. Please try again.')

        if resp.status_code == 404 and attempt == 0 and not _config('GEMINI_MODEL'):
            log.warning('Gemini model %s not found; re-selecting model', model)
            model = current_model(key, refresh=True)
            continue
        bad_key = resp.status_code == 400 and 'API_KEY_INVALID' in resp.text  # Google uses 400 for bad keys
        if resp.status_code in (401, 403) or bad_key:
            log.error('Gemini rejected the API key (HTTP %s)', resp.status_code)
            raise GeminiError('AI is not configured correctly. Please contact support.')
        if resp.status_code == 429:
            raise GeminiError('AI is busy right now. Please try again in a minute.')
        if resp.status_code != 200:
            log.warning('Gemini HTTP %s from model %s', resp.status_code, model)
            raise GeminiError('AI service is temporarily unavailable. Please try again later.')
        break

    try:
        text = resp.json()['candidates'][0]['content']['parts'][0]['text']
        text = re.sub(r'^```json\s*', '', text.strip())
        text = re.sub(r'\s*```$', '', text.strip())
        return json.loads(text)
    except (KeyError, IndexError, ValueError) as e:
        log.warning('Gemini returned an unexpected reply: %s', type(e).__name__)
        raise GeminiError('AI returned an unexpected answer. Please try again.')
