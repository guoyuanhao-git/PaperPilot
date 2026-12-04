import tempfile
from datetime import date, timedelta
import unittest
from pathlib import Path
from unittest.mock import patch

from paperpilot import collections, embodied_daily as feed, hotspot_triage, store


class EmbodiedDaily(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.scope = store.scope({'directory': Path(self.temp.name) / 'one'})
        self.scope.__enter__()
        store.init()
        self.paper = {'id': '2610.12345v2', 'title': 'A robot paper', 'abstract': 'Original abstract',
                      'summary': 'English summary', 'translations': {'zh': {'summary': '中文概括'}},
                      'reading_status': 'ready', 'hf_dates': ['2026-10-01'], 'slide_count': 5, 'downloads': {'pdf': 'https://example.org/deck.pdf'}}
        self.response = {'version': 1, 'papers': [self.paper, self.paper]}

    def tearDown(self):
        self.scope.__exit__(None, None, None)
        self.temp.cleanup()

    def test_star_invite_dismissal_persists_per_account(self):
        self.assertFalse(feed.links()['star_invite_dismissed'])
        feed.dismiss_star_invite()
        feed.dismiss_star_invite()
        with store.scope({'directory': Path(self.temp.name) / 'two'}):
            store.init()
            self.assertFalse(feed.links()['star_invite_dismissed'])
        self.assertTrue(feed.links()['star_invite_dismissed'])

    def test_normalization_preserves_original_evidence(self):
        value = feed.normalize(self.paper)
        self.assertEqual(value['id'], '2610.12345')
        self.assertEqual(value['abstract'], 'Original abstract')
        self.assertEqual(value['summary'], '中文概括')
        self.assertTrue(value['reading_ready'])
        del self.paper['abstract']
        self.assertEqual(feed.normalize(self.paper)['abstract'], '')
        self.assertEqual(value['paper_url'], 'https://arxiv.org/abs/2610.12345')

    def test_cache_dedup_and_outage(self):
        with patch.object(feed, 'fetch', return_value=self.response) as fetch:
            result = feed.listing('2026-10-01')
            self.assertEqual(len(result['items']), 1)
            self.assertEqual(feed.listing('2026-10-01')['id'], result['id'])
            fetch.assert_called_once_with('/data/catalog.json')
        result['fetched_at'] = 0
        store.save('embodied_listing', result)
        with patch.object(feed, 'fetch', side_effect=OSError('offline')):
            self.assertTrue(feed.listing('2026-10-01')['stale'])
            with self.assertRaises(ValueError):
                feed.listing('2026-10-02')

    def test_popular_matches_official_eligibility_boundaries_ties_and_cap(self):
        today = date(2026, 10, 31)
        def row(i, age, likes):
            return {**self.paper, 'id': f'2610.{i:05d}', 'likes': likes,
                    'downloads': {'pdf': 'slides.pdf', 'pptx': 'slides.pptx'},
                    'hf_dates': [(today - timedelta(days=age)).isoformat()]}
        rows = [row(i, 0, 2) for i in range(13, 0, -1)]
        rows += [row(20, 6, 42), row(21, 7, 70), row(22, 29, 90), row(23, 30, 100),
                 row(24, -1, 101), {**row(25, 0, 500), 'downloads': {'pdf': 'preview'}},
                 {**row(26, 0, 40), 'hf_dates': ['2026-05-12', '2026-10-28']}]
        rows += [rows[-1]]
        week = feed.popular_items(rows, today, 7)
        month = feed.popular_items(rows, today, 30)
        self.assertEqual([p['id'] for p in week], [f'2610.{i:05d}' for i in [20,26,*range(1,11)]])
        self.assertEqual([p['id'] for p in month[:4]], [f'2610.{i:05d}' for i in [22,21,20,26]])
        self.assertEqual([p['rank'] for p in week], list(range(1,13)))
        self.assertEqual(week[0]['likes'], 42)

    def test_popular_snapshots_support_local_actions_and_period_specific_fallback(self):
        today = feed.datetime.now(feed.ZoneInfo('Asia/Shanghai')).date().isoformat()
        self.paper.update(hf_dates=[today], downloads={'pdf':'slides.pdf','pptx':'slides.pptx'})
        with patch.object(feed, 'fetch', return_value=self.response):
            week = feed.listing(days='7')
            self.assertEqual(week['as_of'], today)
            self.assertEqual(feed.listing(days=7)['id'], week['id'])
            self.assertNotEqual(feed.listing(today)['id'], week['id'])
            self.assertEqual(collections.save('embodied-daily', week['id'], '2610.12345')['paper']['likes'], 0)
        store.save('embodied_listing', {**week, 'fetched_at':0})
        with patch.object(feed, 'fetch', side_effect=OSError('offline')):
            self.assertTrue(feed.listing(days=7)['stale'])
            for args in ({'days':30}, {'days':8}, {'days':'7', 'day':today}):
                with self.assertRaises(ValueError):
                    feed.listing(**args)

    def test_wrong_day_and_invalid_id_rejected(self):
        with patch.object(feed, 'fetch', return_value=self.response):
            self.assertEqual(feed.listing('2026-10-02')['items'], [])
        for ident in ['https://other.test', '../secrets', '2610.12345&admin=1']:
            with self.assertRaises(ValueError):
                feed.preview(ident)
        with patch.object(feed, 'fetch', return_value=self.response):
            with self.assertRaises(ValueError):
                feed.preview('2610.99999')

    def test_local_queue_skip_recovery_and_account_isolation(self):
        with patch.object(feed, 'fetch', return_value=self.response):
            result = feed.preview('2610.12345')
        self.assertEqual(store.all_objects('favorite'), [])  # Preview never subscribes.
        favorite = collections.save('embodied-daily', result['id'], '2610.12345')
        store.save('hf_listing', {'id': 'hf', 'items': [feed.normalize(self.paper)]})
        self.assertEqual(collections.save('hf-listing', 'hf', '2610.12345')['id'], favorite['id'])
        skipped = hotspot_triage.skip({'origin': 'embodied-daily', 'run_id': result['id'], 'paper_id': '2610.12345'})
        store.remove('embodied_listing', result['id'])
        hotspot_triage.restore(skipped['id'])
        self.assertEqual(collections.resolve('hotspot-recovered', skipped['id'], '2610.12345')['title'], self.paper['title'])
        with store.scope({'directory': Path(self.temp.name) / 'two'}):
            store.init()
            self.assertEqual(store.all_objects('favorite'), [])
            self.assertEqual(store.all_objects('embodied_listing'), [])
            with self.assertRaises(ValueError):
                collections.resolve('hotspot-recovered', skipped['id'], '2610.12345')

    def test_configured_public_origin(self):
        with patch.dict('os.environ', {'PAPERPILOT_EMBODIED_DAILY_URL': 'https://daily.example.org/'}):
            self.assertTrue(feed.normalize(self.paper)['reading_url'].startswith('https://daily.example.org/reader.html?'))
        with patch.dict('os.environ', {'PAPERPILOT_EMBODIED_DAILY_URL': 'https://user:secret@example.org'}):
            with self.assertRaises(ValueError):
                feed.base_url()
