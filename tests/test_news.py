"""Tests for Daily Money News parsing and matching (app/news.py).

Run: python3 -m unittest discover tests   (or: pytest tests)
"""
import importlib.util
import os
import unittest
from datetime import datetime, timezone

# Load app/news.py directly so these tests don't need Flask installed.
_PATH = os.path.join(os.path.dirname(__file__), '..', 'app', 'news.py')
_spec = importlib.util.spec_from_file_location('news', _PATH)
news = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(news)

RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Feed</title>
<item><title>RBI keeps repo rate at 6%</title><link>https://example.com/a</link>
  <description><![CDATA[<p>The central bank &amp; its <b>policy</b> panel held rates.</p>]]></description>
  <pubDate>Tue, 29 Dec 2026 16:18:28 +0530</pubDate></item>
<item><title>Man arrested for theft</title><link>https://example.com/b</link>
  <description>Police arrested a man.</description><pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate></item>
<item><title>No link item</title></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Atom</title>
<entry><title>Sensex hits record</title><link href="https://example.com/c"/>
  <summary>Markets rallied.</summary><updated>2026-12-29T22:29:00+05:30</updated></entry>
</feed>"""

NATIONAL = ('t_nat', 'Test', 'https://x', 'national', None, ())
STATE = ('t_state', 'Test', 'https://x', 'state', None, ('Tamil Nadu',))


class ParseTests(unittest.TestCase):

    def test_rss(self):
        items = news.parse_feed(RSS, NATIONAL)
        self.assertEqual([a['link'] for a in items], ['https://example.com/a', 'https://example.com/b'])
        a = items[0]
        self.assertEqual(a['summary'], 'The central bank & its policy panel held rates.')  # HTML stripped
        self.assertEqual(a['published_at'], datetime(2026, 12, 29, 10, 48, 28, tzinfo=timezone.utc))
        self.assertEqual((a['scope'], a['source']), ('national', 'Test'))

    def test_atom(self):
        items = news.parse_feed(ATOM, NATIONAL)
        self.assertEqual(items[0]['link'], 'https://example.com/c')
        self.assertEqual(items[0]['published_at'], datetime(2026, 12, 29, 16, 59, tzinfo=timezone.utc))

    def test_state_feed_keeps_only_money_news(self):
        items = news.parse_feed(RSS, STATE)
        self.assertEqual([a['title'] for a in items], ['RBI keeps repo rate at 6%'])

    def test_bad_xml(self):
        self.assertEqual(news.parse_feed(b'<html><body>blocked', NATIONAL), [])

    def test_long_summary_trimmed(self):
        rss = RSS.replace(b'Police arrested a man.', b'word ' * 200)
        b = news.parse_feed(rss, NATIONAL)[1]
        self.assertLessEqual(len(b['summary']), news.SUMMARY_CHARS + 1)
        self.assertTrue(b['summary'].endswith('…'))

    def test_ist_default_for_dates_without_zone(self):
        self.assertEqual(news._parse_date('29 Dec, 2026'), datetime(2026, 12, 28, 18, 30, tzinfo=timezone.utc))


class MatchingTests(unittest.TestCase):

    def test_acronyms_are_case_sensitive(self):
        it_story = {'title': 'IT hiring picks up in Bengaluru', 'summary': ''}
        not_it = {'title': 'Why it matters for the city', 'summary': ''}
        self.assertTrue(news.matches_profession(it_story, 'IT/Software'))
        self.assertFalse(news.matches_profession(not_it, 'IT/Software'))
        self.assertTrue(news.matches_profession({'title': 'Centre hikes DA by 3%', 'summary': ''}, 'Government Employee'))
        self.assertFalse(news.matches_profession({'title': 'Data centres expand', 'summary': ''}, 'Government Employee'))

    def test_topic_feed_counts_for_profession(self):
        self.assertTrue(news.matches_profession({'title': 'Anything', 'summary': '', 'topic': 'agri'}, 'Farmer/Agriculture'))
        self.assertFalse(news.matches_profession({'title': 'Anything', 'summary': '', 'topic': 'agri'}, 'Retired'))

    def test_keyword_match_outranks_topic_only(self):
        topic_only = {'title': 'Coca-Cola India profit falls', 'summary': '', 'topic': 'agri'}
        on_topic = {'title': 'Rabi wheat crop at risk as farmers await rain', 'summary': '', 'topic': 'agri'}
        self.assertGreater(news.profession_score(on_topic, 'Farmer/Agriculture'),
                           news.profession_score(topic_only, 'Farmer/Agriculture'))
        self.assertEqual(news.profession_score(topic_only, 'Farmer/Agriculture'), 1)

    def test_noisy_words_are_not_money_news(self):
        self.assertFalse(news.is_finance_news('Revenue officials begin two-day protest'))
        self.assertTrue(news.is_finance_news('State hikes stamp duty on property'))

    def test_unknown_profession(self):
        self.assertFalse(news.matches_profession({'title': 'RBI policy', 'summary': ''}, 'Other'))
        self.assertFalse(news.matches_profession({'title': 'RBI policy', 'summary': ''}, None))

    def test_state_matching(self):
        tn = {'feed_id': 'toi_chennai', 'scope': 'state', 'title': 'Chennai metro fares to rise', 'summary': ''}
        self.assertTrue(news.matches_state(tn, 'Tamil Nadu'))
        self.assertFalse(news.matches_state(tn, 'Kerala'))
        other = {'feed_id': 'hindu_other', 'scope': 'state', 'title': 'Madhya Pradesh announces farm loan waiver', 'summary': ''}
        self.assertTrue(news.matches_state(other, 'Madhya Pradesh'))
        national = {'feed_id': 'et_economy', 'scope': 'national', 'title': 'Gujarat attracts record investment', 'summary': ''}
        self.assertTrue(news.matches_state(national, 'Gujarat'))
        self.assertFalse(news.matches_state(national, None))

    def test_every_profession_option_is_mapped(self):
        options = ['IT/Software', 'Doctor/Healthcare', 'Teacher/Education', 'Engineer', 'Business Owner',
                   'Farmer/Agriculture', 'Government Employee', 'Banking/Finance', 'Law/Legal', 'Chartered Accountant',
                   'Artisan/Craftsman', 'Freelancer', 'Student', 'Home Maker', 'Retired']
        self.assertEqual(sorted(options), sorted(news.PROFESSION_TOPICS))

    def test_feed_ids_unique(self):
        ids = [f[0] for f in news.FEEDS]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == '__main__':
    unittest.main()
