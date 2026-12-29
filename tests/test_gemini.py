"""Tests for the shared Gemini client (app/gemini.py).

Run: python3 -m unittest discover tests   (or: pytest tests)
"""
import importlib.util
import logging
import os
import sys
import types
import unittest
from unittest import mock

try:
    import requests  # noqa: F401
except ImportError:  # run without the app's dependencies installed
    stub = types.ModuleType('requests')
    stub.RequestException = type('RequestException', (Exception,), {})
    stub.get = stub.post = None
    sys.modules['requests'] = stub

_PATH = os.path.join(os.path.dirname(__file__), '..', 'app', 'gemini.py')
_spec = importlib.util.spec_from_file_location('gemini', _PATH)
gemini = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gemini)

KEY = 'AQ.secret-test-key-123'
MODELS = [
    {'name': 'models/gemini-2.0-flash', 'supportedGenerationMethods': ['generateContent']},
    {'name': 'models/gemini-3.6-flash', 'supportedGenerationMethods': ['generateContent', 'countTokens']},
    {'name': 'models/gemini-3.10-flash', 'supportedGenerationMethods': ['generateContent']},
    {'name': 'models/gemini-4.0-flash-lite', 'supportedGenerationMethods': ['generateContent']},
    {'name': 'models/gemini-4.0-flash-preview-05-20', 'supportedGenerationMethods': ['generateContent']},
    {'name': 'models/gemini-5.0-flash', 'supportedGenerationMethods': ['embedContent']},
    {'name': 'models/gemini-3.6-pro', 'supportedGenerationMethods': ['generateContent']},
]


def response(status, payload=None):
    r = mock.Mock(status_code=status)
    r.json.return_value = payload or {}
    r.raise_for_status = mock.Mock()
    return r


def reply(obj):
    import json
    return response(200, {'candidates': [{'content': {'parts': [{'text': '```json\n' + json.dumps(obj) + '\n```'}]}}]})


class PickModelTests(unittest.TestCase):

    def test_newest_stable_flash_with_generate_content(self):
        # 3.10 > 3.6 numerically; lite, preview, pro and embed-only models are skipped
        self.assertEqual(gemini.pick_model(MODELS), 'gemini-3.10-flash')

    def test_none_when_no_match(self):
        self.assertIsNone(gemini.pick_model([]))
        self.assertIsNone(gemini.pick_model([{'name': 'models/gemini-3.6-pro', 'supportedGenerationMethods': ['generateContent']}]))


class GenerateJsonTests(unittest.TestCase):

    def setUp(self):
        gemini._model_cache['name'] = None
        env = {'GEMINI_API_KEY': KEY}
        self.env = mock.patch.dict(os.environ, env, clear=False)
        self.env.start()
        os.environ.pop('GEMINI_MODEL', None)

    def tearDown(self):
        self.env.stop()

    def test_key_sent_in_header_not_url(self):
        with mock.patch.object(gemini.requests, 'get', return_value=response(200, {'models': MODELS})), \
             mock.patch.object(gemini.requests, 'post', return_value=reply({'ok': 1})) as post:
            self.assertEqual(gemini.generate_json('hi'), {'ok': 1})
        url = post.call_args[0][0]
        self.assertNotIn(KEY, url)
        self.assertTrue(url.endswith('/models/gemini-3.10-flash:generateContent'))
        self.assertEqual(post.call_args[1]['headers']['x-goog-api-key'], KEY)

    def test_retired_model_is_reselected(self):
        gemini._model_cache['name'] = 'gemini-2.0-flash'  # cached before Google retired it
        with mock.patch.object(gemini.requests, 'get', return_value=response(200, {'models': MODELS})), \
             mock.patch.object(gemini.requests, 'post', side_effect=[response(404), reply({'ok': 2})]) as post:
            self.assertEqual(gemini.generate_json('hi'), {'ok': 2})
        self.assertIn('gemini-3.10-flash', post.call_args_list[1][0][0])

    def test_pinned_model_is_used(self):
        with mock.patch.dict(os.environ, {'GEMINI_MODEL': 'gemini-custom'}), \
             mock.patch.object(gemini.requests, 'post', return_value=reply({'ok': 3})) as post:
            gemini.generate_json('hi')
        self.assertIn('/models/gemini-custom:', post.call_args[0][0])

    def test_errors_never_contain_the_key(self):
        cases = [response(401), response(429), response(500), response(404)]
        with self.assertLogs(level=logging.DEBUG) as logs:
            logging.getLogger().debug('start')
            for r in cases:
                gemini._model_cache['name'] = 'gemini-3.6-flash'
                with mock.patch.object(gemini.requests, 'get', return_value=response(500)), \
                     mock.patch.object(gemini.requests, 'post', return_value=r):
                    with self.assertRaises(gemini.GeminiError) as ctx:
                        gemini.generate_json('hi')
                self.assertNotIn(KEY, str(ctx.exception))
                self.assertNotIn('googleapis', str(ctx.exception))
        self.assertFalse(any(KEY in line for line in logs.output))

    def test_network_error_is_safe(self):
        err = gemini.requests.RequestException(f'Connection failed for url ...?key={KEY}')
        gemini._model_cache['name'] = 'gemini-3.6-flash'
        with mock.patch.object(gemini.requests, 'post', side_effect=err):
            with self.assertRaises(gemini.GeminiError) as ctx:
                gemini.generate_json('hi')
        self.assertNotIn(KEY, str(ctx.exception))

    def test_missing_key(self):
        with mock.patch.dict(os.environ, {'GEMINI_API_KEY': ''}):
            with self.assertRaises(gemini.GeminiError):
                gemini.generate_json('hi')


if __name__ == '__main__':
    unittest.main()
