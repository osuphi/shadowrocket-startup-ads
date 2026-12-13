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

    def test_opaque_names_and_country_registrations(self):
        supported = {'opaque.net', 'ad4.com.cn', 'ads.co.uk', 'xyz.site.example'}
        singles = {'single.net', 'tracking.one.net', 'ads.publisher.org'}
        unsafe = {'login.example.org', 'ads.local', 'ads.0.1', 'co.uk', 'com.cn',
                  'cloudfront.net', 'login.ads.example.net', 'pay.example.net',
                  'static.shared.example', 'api2.example.net'}
        data = {key: set() for key in ads.FEEDS}
        data.update(easylist=supported | unsafe | {'single.net', 'tracking.one.net'},
                    china={'single.net'}, hagezi=supported | unsafe | {'address.example.com', 'ads.publisher.org'})
        balanced, enhanced = ads.select(data, set(), set())
        self.assertEqual(set(balanced), supported)
        self.assertEqual(set(enhanced), supported | (singles - {'tracking.one.net'}))

    def test_suffix_requires_review_consensus_and_no_protected_descendant(self):
        root = 'popads.net'
        entries = {root: ['hagezi', 'easylist'], 'unreviewed.net': ['hagezi', 'easylist']}
        def accepted(protected=(), hashed=()):
            return ads.safe_suffixes(entries, {root}, protected, hashed)
        self.assertEqual(accepted(), {root})
        self.assertEqual(accepted({'help.popads.net'}), set())
        self.assertEqual(accepted({'notpopads.net'}), {root})
        self.assertEqual(accepted(hashed={ads.digest(root)}), set())
        entries[root] = ['easylist', 'china']
        self.assertEqual(accepted(), set())
        entries[root] = ['hagezi', 'lowe']
        self.assertEqual(accepted(), set())

    def test_suffix_and_exact_additions_respect_all_service_routes_and_exceptions(self):
        config = """[Rule]
RULE-SET,https://example.org/Service.list,PROXY
RULE-SET,https://example.org/China.list,DIRECT
FINAL,PROXY"""
        lists = {'Service': [('DOMAIN-SUFFIX', 'service.net'), ('DOMAIN', 'keep.business.net')],
                 'China': [('DOMAIN-SUFFIX', 'cn')]}
        policy = dict(protected_test_hosts=[], test_cases=[], protected_suffixes=[],
                      excluded_shared_suffixes=[], extra_ad_exceptions=[], ad_protected_first_labels=['msg'],
                      reviewed_ad_suffixes=['business.net', 'popads.net', 'popcash.net', 'ad-delivery.net'])
        candidates = ['business.net', 'popads.net', 'popcash.net', 'ad-delivery.net', 'a.popads.net',
                      'shop.service.net', 'keep.business.net', 'msg1.example.org', 'creative.cn']
        feeds = {k: dict(names=[], exceptions=[], exception_parents=[]) for k in ads.FEEDS}
        feeds['easylist']['names'] = candidates
        feeds['china']['exceptions'] = ['allow.popcash.net']
        feeds['chengfeng']['exception_parents'] = [ads.digest('ad-delivery.net')]
        def build(hosts):
            return ads.additions(config, lists, policy, hosts, '\n'.join(candidates), feeds)
        (balanced, enhanced), (promoted, _) = build(set())
        self.assertEqual(promoted, {'popads.net'})
        self.assertEqual(set(balanced), {'business.net', 'popads.net', 'popcash.net', 'ad-delivery.net', 'creative.cn'})
        self.assertEqual(balanced, enhanced)
        self.assertEqual(build({'module.popads.net'})[1], (set(), set()))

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

    def test_adguard_only_native_server_sections_can_vote(self):
        text = """! Title: AdGuard DNS filter
! Source name: AdGuard Base filter ad servers
||a.example.net^
||ignore.example.org^$third-party
! Source name: AdGuard Chinese filter ad servers
||mobile.example.net^
! Source name: AdGuard Mobile Ads filter ad servers
||app.example.net^
! Source name: EasyList ad servers
||dup.example.net^
! Source name: AdGuard Tracking Protection filter first-party trackers
||tracking.example.net^
! Source name: Exception rules
@@||safe.mobile.example.net^"""
        names, exceptions = ads.adguard_sections(text, minimum={})
        self.assertEqual(names, {'a.example.net', 'mobile.example.net', 'app.example.net'})
        self.assertEqual(exceptions, {'safe.mobile.example.net'})
        with self.assertRaises(routing.SourceError):
            ads.adguard_sections(text.split('! Source name: Exception')[0], minimum={})
        with self.assertRaisesRegex(routing.SourceError, 'Truncated AdGuard'):
            ads.snapshot('adguard', text)

    def test_adguard_vote_and_mobile_review_cannot_override_veto(self):
        d = {k: set() for k in ads.FEEDS}
        d.update(hagezi={'special.mobile.net', 'keep.mobile.net'}, easylist={'both.net'},
                 adguard={'both.net', 'single.net'})
        balanced, enhanced = ads.select(d, set(), {'keep.mobile.net'}, mobile=d['hagezi'])
        self.assertEqual(set(balanced), {'both.net'})
        self.assertEqual(set(enhanced), {'both.net', 'single.net', 'special.mobile.net'})

    def test_network_expansion_requires_root_consensus_and_child_safety(self):
        group = {'snapads.com': ['hagezi', 'lowe'], 'ads.publisher.net': ['easylist', 'hagezi'],
                 'cloudfront.net': ['easylist', 'hagezi'], 'adserver.net': ['adguard']}
        self.assertEqual(ads.safe_suffixes(group, set(group), set(), set(), enhanced=True), {'snapads.com'})
        self.assertFalse(ads.safe_suffixes(group, set(group), {'pay.snapads.com'}, set(), enhanced=True))
        self.assertFalse(ads.safe_suffixes(group, set(group), set(), {ads.digest('snapads.com')}, enhanced=True))

    def test_enhanced_detects_network_and_reverts_when_child_is_protected(self):
        config = '[Rule]\nFINAL,PROXY'
        policy = dict(protected_test_hosts=[], test_cases=[], protected_suffixes=[],
                      excluded_shared_suffixes=[], extra_ad_exceptions=[],
                      ad_protected_first_labels=['login'], reviewed_ad_suffixes=[])
        feeds = {k: dict(names=[], exceptions=[], exception_parents=[]) for k in ads.FEEDS}
        names = ['alphaadserver.net', 'other.example.net', 'child.alphaadserver.net']
        feeds['easylist']['names'] = names
        def build():
            return ads.additions(config, {}, policy, set(), '\n'.join(names), feeds)
        (balanced, enhanced), networks = build()
        self.assertEqual(networks, (set(), {'alphaadserver.net'}))
        self.assertIn('child.alphaadserver.net', balanced)
        self.assertNotIn('child.alphaadserver.net', enhanced)
        feeds['adguard']['exceptions'] = ['allow.alphaadserver.net']
        (_, enhanced), networks = build()
        self.assertEqual(networks, (set(), set()))
        self.assertIn('child.alphaadserver.net', enhanced)

    def test_service_guard_and_new_app_rules_are_separate(self):
        policy = dict(protected_test_hosts=[], test_cases=[], protected_suffixes=[],
                      excluded_shared_suffixes=[], extra_ad_exceptions=[],
                      ad_protected_first_labels=[], reviewed_ad_suffixes=[])
        feeds = {k: dict(names=[], exceptions=[], exception_parents=[]) for k in ads.FEEDS}
        names = ['netflix.com', 'video.netflix.com', 'ads.netflix.com', 'ad.extra.net']
        feeds['adguard']['names'] = names
        feeds['adguard']['sample'] = ['not-a-vote.net']
        extra = dict(services={'Netflix': ['netflix.com']}, service_ad_hosts=['ads.netflix.com'])
        (balanced, enhanced), _ = ads.additions('[Rule]\nFINAL,PROXY', {}, policy, set(),
                                               '\n'.join(names), feeds, extra)
        self.assertEqual(set(balanced), {'ads.netflix.com', 'ad.extra.net'})
        self.assertEqual(balanced, enhanced)
