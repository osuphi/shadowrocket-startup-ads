"""Offline integration checks for the additional rule sources and editions."""
import unittest

from routing import ad_profiles as ads
from routing import sync_routing as routing


class ProfileTests(unittest.TestCase):
    def test_only_unconditional_domains_and_exception_veto(self):
        rules = """||ads.example.com^
||adserver.example.com^$third-party
||ad.example.com/path
||ads.example.net^
@@||example.net/safe$document
||*.example.org^
||192.0.2.1^
example.com##.ad
||ads.example.com^"""
        hits, veto = ads.parse('easylist', rules)
        self.assertEqual(hits, {'ads.example.com', 'ads.example.net'})
        self.assertEqual(veto, {'example.net'})

    def test_conditional_or_script_rules_never_become_votes(self):
        hits, _ = ads.parse('chengfeng', '||ad.news.cn/\n||ad.other.cn/$script\n||foo.cn/ad/\nlogin.cn')
        self.assertEqual(hits, {'ad.news.cn'})
        hits, _ = ads.parse('lowe', '127.0.0.1 ads.publisher.org\n0.0.0.0 tracker.invalid.com')
        self.assertEqual(hits, {'ads.publisher.org', 'tracker.invalid.com'})

    def test_non_ad_names_and_country_registrations(self):
        for host in ('ad4.com.cn', 'ads.co.uk', 'ad.com', 'address.example.com', 'ads.local', 'ads.0.1'):
            self.assertIsNone(ads.kind(host))

    def test_reject_incomplete_or_wrong_source(self):
        for key in ads.FEEDS:
            for value in ['<html>retry</html>', '||ad.example.com^', '']:
                with self.subTest(key=key), self.assertRaises(routing.SourceError):
                    ads.snapshot(key, value)

    def test_votes_are_distinct_and_exact(self):
        data = {
            'easylist': {'ad.a.test', 'ads.b.test', 'ad.a.test', 'tracking.news.test', 'ads.blocked.test'},
            'china': {'ads.b.test'},
            'hagezi': {'ad.a.test', 'tracking.news.test', 'analytics.alone.test'},
            'chengfeng': set(),
            'lowe': {ads.digest('ad.only-low.test')},
        }
        balanced, enhanced = ads.select(data, set(), {'blocked.test'})
        self.assertEqual(set(balanced), {'ad.a.test'})
        self.assertEqual(set(enhanced), {'ad.a.test', 'ads.b.test', 'tracking.news.test'})

    def test_exceptions_and_normal_requests_override_votes(self):
        blocked = {'ad.12306.cn', 'ads.alipay.com', 'ads.wechat.com', 'ads.gvt2.com',
                   'ads.sentry.io', 'login.example.org', 'ads.foo.example.net', 'ads.private.test'}
        data = {key: set() for key in ads.FEEDS}
        data.update(hagezi=blocked, easylist=blocked)
        self.assertEqual(ads.select(data, {'ads.private.test'}, {'12306.cn', 'alipay.com', 'wechat.com',
                         'gvt2.com', 'sentry.io', 'example.net'}), ({}, {}))

    def test_hashed_corroboration_and_exception_veto(self):
        host = 'adbox.example.org'
        data = {k: set() for k in ads.FEEDS}
        data.update(hagezi={host}, chengfeng={ads.digest(host)})
        self.assertEqual(ads.select(data, set(), set())[0][host], ['hagezi', 'chengfeng'])
        self.assertEqual(ads.select(data, set(), set(), {ads.digest('example.org')}), ({}, {}))
