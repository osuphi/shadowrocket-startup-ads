"""Exercise the scheduled build with real checked inputs and a simulated network."""
import json
import re
from pathlib import Path
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

import sync_all as daily
from routing import sync_routing as r

ROOT = Path(__file__).resolve().parent
REPO = 'osuphi/shadowrocket-startup-ads'


class DailyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(ROOT / 'snapshots', self.root / 'snapshots')
        for name in ('SyncStatus.json', 'UpdateStatus.json', 'routing/Status.json', 'StartupAds.module'):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        manifest = self.root / 'SyncStatus.json'
        records = json.loads(manifest.read_bytes())
        for entry in records.values():
            entry['fallback_since_utc'] = None
        manifest.write_bytes(json.dumps(records).encode())
        self.now = datetime(2030, 1, 1, tzinfo=timezone.utc)
        self.inputs = {f.name: f.read_text(encoding='utf8') for f in (ROOT / 'snapshots').iterdir()}
        self.offline = set()

    def load(self, group, cache):
        if group in self.offline:
            raise r.SourceError('HTTP 404')
        return ('a' * 40 if group in daily.REPOS else None), {name: self.inputs[name] for name in daily.FILES[group]}

    def build(self):
        return daily.sync(self.root, REPO, 'main', self.now, self.load)

    def test_startup_outage_preserves_weibo_while_ads_update(self):
        self.build()
        self.now += timedelta(days=1)
        self.offline.add('startup')
        self.inputs['hagezi-light.txt'] = re.sub(
            r'(?m)^# Number of entries: (\d+)', lambda m: '# Number of entries: ' + str(int(m[1]) + 1),
            self.inputs['hagezi-light.txt'])
        self.inputs['hagezi-light.txt'] += '\nads.new-publisher.example\n'
        report = self.build()
        self.assertEqual(report['startup']['state'], 'fallback')
        self.assertEqual(report['ads']['state'], 'fresh')
        self.assertIn('ads.new-publisher.example', (self.root / 'routing/ads/ConservativeAds.list').read_text())
        self.assertEqual(json.loads((self.root / 'UpdateStatus.json').read_bytes())['focus_app_counts']['微博'], 2)

    def test_bad_inputs_only_replace_affected_groups(self):
        self.inputs['Google.list'] = 'DOMAIN,only.example.org\n'
        self.inputs['hagezi-light.txt'] = '<html>oops</html>'
        report = self.build()
        self.assertEqual(report['startup']['state'], 'fresh')
        self.assertIn('Google', report['services']['reason'])
        self.assertIn('Advertising', report['ads']['reason'])
        self.assertGreater(report['ads']['rules'], 0)

    def test_ad_rule_drop_and_invalid_startup(self):
        self.inputs['hagezi-light.txt'] = 'googlesyndication.com\n' + ''.join(
            f'item{i}.example.org\n' for i in range(1200))
        self.inputs[daily.MODULE] = '#!name=cropped\n[Map Local]\n[URL Rewrite]\n'
        report = self.build()
        self.assertIn('ConservativeAds', report['ads']['reason'])
        self.assertEqual(report['startup']['state'], 'fallback')
        self.assertEqual(report['services']['state'], 'fresh')

    def test_bad_snapshot_and_missing_manifest_are_fatal(self):
        self.offline.add('ads')
        (self.root / 'snapshots/hagezi-light.txt').write_bytes(b'corrupt')
        with self.assertRaisesRegex(RuntimeError, 'hash mismatch'):
            self.build()
        (self.root / 'SyncStatus.json').unlink()
        with self.assertRaisesRegex(RuntimeError, 'no validated snapshot'):
            self.build()
        self.assertFalse((self.root / 'routing/Shadowrocket-Precision.conf').exists())

    def test_outage_escalates_on_third_day_and_recovers(self):
        self.offline = set(daily.FILES)
        first = self.build()
        self.assertFalse(daily.expired(first))
        self.assertEqual(self.build()['ads']['days'], 1)
        self.now += timedelta(days=1)
        self.assertFalse(daily.expired(self.build()))
        self.now += timedelta(days=1)
        report = self.build()
        self.assertTrue(daily.expired(report))
        self.assertIn('HTTP 404', daily.summary(report))
        self.assertIn('3 天', daily.summary(report))
        self.offline.clear()
        recovered = self.build()
        self.assertFalse(daily.expired(recovered))
        self.assertEqual(recovered['ads']['days'], 0)
        self.assertEqual(recovered['startup']['last_success_utc'], self.now.isoformat())

    def test_bad_target_is_not_eligible_for_fallback(self):
        original = (self.root / 'SyncStatus.json').read_bytes()
        with self.assertRaisesRegex(ValueError, 'invalid repository'):
            daily.sync(self.root, 'invalid', 'main', self.now, self.load)
        self.assertEqual((self.root / 'SyncStatus.json').read_bytes(), original)

    def test_wrong_route_blocks_all_files_even_with_valid_snapshots(self):
        self.inputs['AppleProxy.list'] = re.sub(
            r'(?m)^# TOTAL: (\d+)', lambda m: '# TOTAL: ' + str(int(m[1]) + 3), self.inputs['AppleProxy.list'])
        self.inputs['AppleProxy.list'] += '\nDOMAIN,www.youtube.com\nDOMAIN,github.com\nDOMAIN,www.google.com\n'
        before = (self.root / 'SyncStatus.json').read_bytes()
        with self.assertRaisesRegex(ValueError, 'Route mismatch'):
            self.build()
        self.assertEqual((self.root / 'SyncStatus.json').read_bytes(), before)
        self.assertFalse((self.root / 'routing/Shadowrocket-Precision.conf').exists())

    def test_truncated_sources_are_not_published(self):
        self.inputs['GitHub.list'] = '\n'.join(self.inputs['GitHub.list'].splitlines()[:24])
        self.inputs['hagezi-light.txt'] = self.inputs['hagezi-light.txt'].rstrip().rsplit('\n', 1)[0]
        result = self.build()
        for group in ('services', 'ads'):
            self.assertEqual(result[group]['state'], 'fallback')
            self.assertIn('count', result[group]['reason'])
        self.assertEqual((self.root / 'snapshots/GitHub.list').read_bytes(),
                         (ROOT / 'snapshots/GitHub.list').read_bytes())

    def test_malformed_china_cidr_only_reverts_services(self):
        self.inputs['China.list'] = re.sub(r'(?m)^IP-CIDR,.*$', 'IP-CIDR,198.51.100.1/24',
                                            self.inputs['China.list'], count=1)
        report = self.build()
        self.assertEqual(report['services']['state'], 'fallback')
        self.assertEqual(report['ads']['state'], 'fresh')

    def test_combined_policies_protect_responses_and_shared_hosts(self):
        self.build()
        output = self.root / 'routing'
        config = (output / 'Shadowrocket-Precision.conf').read_text(encoding='utf8')
        lists = {f.stem: r.parse_bm7(f.read_text(encoding='utf8')) for f in output.glob('*/*.list')}
        records = r.expand(config, lists)
        for host, expected in [('ad.12306.cn', '🇨🇳 国内网站'), ('wx.gtimg.com', '💬 国内通讯'),
                               ('gcp.gvt2.com', '🔎 Google'), ('redirector.offline-maps.gvt1.com', '🔎 Google'),
                               ('cache.gvt1.com', '▶️ YouTube'), ('other.akadns.net', '🐟 漏网之鱼'),
                               ('apple.com.akadns.net', '🍎 Apple')]:
            with self.subTest(host=host):
                self.assertEqual(r.route(records, host)['policy'], expected)
        validation = json.loads((output / 'Status.json').read_bytes())['validation']
        self.assertGreater(validation['module_hosts_checked'], 175)
        self.assertTrue(any(row['winner'] == 'SteamCN' and row['reviewed']
                            for row in validation['shadowed_domains']))

    def test_new_whole_host_block_cannot_override_path_rewrites(self):
        before = (self.root / 'SyncStatus.json').read_bytes()
        self.inputs['hagezi-light.txt'] = re.sub(
            r'(?m)^[a-z0-9][^\n]+$', 'ad.lofter.com', self.inputs['hagezi-light.txt'], count=1)
        with self.assertRaisesRegex(ValueError, 'ad.lofter.com'):
            self.build()
        self.assertEqual((self.root / 'SyncStatus.json').read_bytes(), before)

    def test_profiles_share_routes_and_fall_back_independently(self):
        self.offline.add('china')
        report = self.build()
        self.assertEqual(report['china']['state'], 'fallback')
        self.assertEqual(report['easylist']['state'], 'fresh')
        folder = self.root / 'routing'
        base = (folder / 'Shadowrocket-Precision.conf').read_text(encoding='utf8')
        def names(name):
            return set(r.parse_bm7((folder / 'ads' / (name + 'Ads.list')).read_text(encoding='utf8')))
        compatible = names('Conservative')
        balanced, enhanced = names('Balanced'), names('Enhanced')
        self.assertTrue(compatible < balanced and compatible < enhanced)
        policy = json.loads((ROOT / 'routing/extended_policy.json').read_bytes())
        common = set(json.loads((ROOT / 'routing/policy.json').read_bytes())['reviewed_ad_suffixes'])
        common.update(policy['consensus_networks'])
        allowed = common | set(policy['enhanced_networks'])
        roots = {h for kind, h in enhanced if kind == 'DOMAIN-SUFFIX'}
        for kind, h in balanced:
            self.assertTrue((kind, h) in enhanced or daily.profiles.covered(h, set(), roots))
        for entries in (balanced, enhanced):
            new_roots = {h for kind, h in entries - compatible if kind == 'DOMAIN-SUFFIX'}
            for h in new_roots:
                self.assertTrue(h in allowed or daily.profiles.NETWORK.fullmatch(h))
            self.assertTrue(all(h in new_roots or not new_roots.intersection(daily.profiles.suffixes(h))
                                for _, h in entries))
        additions = [f'DOMAIN-SUFFIX,{h},{name}' for name, hosts in policy['services'].items() for h in hosts]
        for edition in ('Balanced', 'Enhanced'):
            config = (folder / f'Shadowrocket-{edition}.conf').read_text(encoding='utf8')
            self.assertIn(f'update-url = https://raw.githubusercontent.com/{REPO}/main/routing/Shadowrocket-{edition}.conf', config)
            expected = [line.replace('ConservativeAds', edition + 'Ads')
                        for line in r.parse_config(base)['Rule']]
            self.assertEqual(r.parse_config(config)['Rule'], expected[:-2] + additions + expected[-2:])
            self.assertEqual(r.parse_config(config)['General'],
                             [line.replace('Shadowrocket-Precision', 'Shadowrocket-' + edition)
                              for line in r.parse_config(base)['General']])
            old_groups = r.parse_config(base)['Proxy Group']
            self.assertEqual(r.parse_config(config)['Proxy Group'][:len(old_groups)], old_groups)
        profile = json.loads((folder / 'Profiles.json').read_bytes())
        for name in ('Balanced', 'Enhanced'):
            self.assertGreaterEqual(profile[name]['route_cases_passed'], 128 + 2 * len(additions))
            self.assertEqual(profile[name]['sample_hits'], report['ads']['sample_hits'][name])
            self.assertGreater(profile[name]['sample_size'], 0)
            self.assertLessEqual(profile[name]['sample_hits'], profile[name]['sample_size'])
            self.assertGreaterEqual(profile[name]['module_hosts_checked'], 226)
        self.assertTrue(all(len(set('easylist' if s == 'china' else s for s in sources)) >= 2
                            for sources in profile['Balanced']['added'].values()))

    def test_bad_extra_source_uses_last_valid_snapshot(self):
        self.inputs['adguard.json'] = '<html>outage</html>'
        self.inputs['easylist.json'] = '<html>outage</html>'
        report = self.build()
        self.assertEqual(report['easylist']['state'], 'fallback')
        self.assertEqual(report['adguard']['state'], 'fallback')
        self.assertEqual((self.root/'snapshots/adguard.json').read_bytes(),
                         (ROOT/'snapshots/adguard.json').read_bytes())
        self.assertEqual(report['ads']['state'], 'fresh')
        self.assertEqual((self.root/'snapshots/easylist.json').read_bytes(),
                         (ROOT/'snapshots/easylist.json').read_bytes())
