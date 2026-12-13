"""Scheduled sync. Publish only a fully validated combination of public inputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.parse import urlsplit

import sync_module as startup
from routing import ad_profiles as profiles
from routing import sync_routing as routing

LOCAL = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent
MODULE = 'blockAds.srmodule.txt'
FILES = {'startup': [MODULE], 'services': routing.SERVICE_FILES, 'ads': ['hagezi-light.txt']}
FILES.update({key: [key + '.json'] for key in profiles.FEEDS})
REPOS = {'services': routing.BM7, 'ads': routing.HAGEZI}


def download(group, cache):
    if group in profiles.FEEDS:
        return profiles.download(group)
    if group == 'startup':
        return None, {MODULE: startup.download()}
    return routing.download_group(REPOS[group], cache)


def hashes(files):
    return {name: hashlib.sha256(text.encode()).hexdigest() for name, text in files.items()}


def restore(root, group, previous):
    if group not in previous:
        raise RuntimeError(f'{group}: no validated snapshot available')
    record = previous[group]
    files = {name: (root / 'snapshots' / name).read_bytes().decode() for name in FILES[group]}
    if hashes(files) != record['sha256']:
        raise RuntimeError(f'{group}: snapshot hash mismatch')
    return record['commit'], files


def sync(root, repo, branch, now, load=download):
    with tempfile.TemporaryDirectory(dir=root) as directory:
        stage = Path(directory)
        cache = stage / 'inputs'
        cache.mkdir()
        output = stage / 'publish'
        (output / 'routing').mkdir(parents=True)
        for name in ('routing/Status.json', 'StartupAds.module', 'UpdateStatus.json'):
            if (root / name).exists():
                shutil.copyfile(root / name, output / name)
        manifest = root / 'SyncStatus.json'
        previous = json.loads(manifest.read_bytes()) if manifest.exists() else {}
        selected, failures = {}, {}

        def fallback(group, error):
            if group in failures:
                raise error
            selected[group] = restore(root, group, previous)
            failures[group] = str(error)

        with ThreadPoolExecutor(max_workers=len(FILES)) as pool:
            pending = {key: pool.submit(load, key, cache) for key in FILES}
            for group, future in pending.items():
                try:
                    selected[group] = future.result()
                except routing.SourceError as error:
                    fallback(group, error)

        policy = json.loads((ROOT / 'reviewed_rules.json').read_bytes())
        while True:
            source = selected['startup'][1][MODULE]
            try:
                startup.check_format(source)
                mode = 'snapshot' if 'startup' in failures else 'public-download'
                module = startup.generate(source, repo, branch, output, mode, policy)
                break
            except (startup.CoverageLoss, routing.SourceError) as error:
                fallback('startup', error)

        # Whole-host rejects must not preempt URL-specific rewrites or protected requests.
        module_hosts = set(module['rewrite_hosts'])
        module_hosts.update(urlsplit(case['url']).hostname for case in policy['regression_cases']
                            if case['expected_section'] is None)
        while True:
            routing.save_inputs(cache, {repo_id: selected[group] for group, repo_id in REPOS.items()})
            try:
                routes = routing.build(cache, output / 'routing', repo, module_hosts)
                break
            except routing.InvalidInput as error:
                fallback(error.group, error)

        for item in routes['validation']['shadowed_domains']:
            if not item['reviewed']:
                print(f"::warning::{item['host']} ({item['source']}) covered by {item['winner']}")
        feeds = {}
        for key in profiles.FEEDS:
            while True:
                try:
                    text = selected[key][1][key + '.json']
                    feeds[key] = profiles.decode(key, text, previous.get(key, {}).get('rules', 0))
                    break
                except routing.SourceError as error:
                    fallback(key, error)
        editions = profiles.build(output / 'routing', repo, module_hosts,
                                  selected['ads'][1]['hagezi-light.txt'], feeds)
        counts = routes['counts']
        totals = {'startup': module['rules'], 'ads': counts['ConservativeAds'],
                  'services': sum(counts[name] for name in routing.SOURCES)}
        totals.update({key: len(data['names']) for key, data in feeds.items()})
        report = {}
        (output / 'snapshots').mkdir()
        for group, (sha, files) in selected.items():
            old = previous.get(group, {})
            failed = group in failures
            last = old['last_success_utc'] if failed else now.isoformat()
            since = (old.get('fallback_since_utc') or now.isoformat()) if failed else None
            days = 0
            if since:
                start = datetime.fromisoformat(since).astimezone(LOCAL).date()
                days = (now.astimezone(LOCAL).date() - start).days + 1
            report[group] = dict(days=days, fallback_since_utc=since, state='fallback' if failed else 'fresh',
                                 reason=failures.get(group), rules=totals[group],
                                 checked_at_utc=now.isoformat(), last_success_utc=last,
                                 commit=sha, sha256=hashes(files))
            if group == 'ads':
                report[group]['profiles'] = {name: values['rules'] for name, values in editions.items()}
                report[group]['sample_hits'] = {k: editions[k]['sample_hits'] for k in profiles.EDITIONS}
                report[group]['sample_size'] = editions['Enhanced']['sample_size']
            for name in FILES[group]:
                (output / 'snapshots' / name).write_bytes(files[name].encode())
        (output / 'SyncStatus.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
        shutil.copytree(output, root, dirs_exist_ok=True)
        return report


def expired(report):
    return any(item['days'] >= 3 for item in report.values())


def summary(report):
    labels = {'startup': '开屏广告 · fmz200', 'services': '业务分流 · blackmatrix7', 'ads': '广告域名 · HaGeZi', **profiles.LABELS}
    rows = ['## 规则同步', '', '| 数据源 | 状态 | 规则数 | 最近成功检查（北京时间） | 原因 |',
            '|---|---|---:|---|---|']
    for group, item in report.items():
        last = datetime.fromisoformat(item['last_success_utc']).astimezone(LOCAL)
        days = item['days']
        state = '正常' if not days else f'回退第 {days} 天'
        rows.append(f"| {labels[group]} | {state} | {item['rules']} | {last:%Y-%m-%d %H:%M} | {item['reason'] or '—'} |")
    if 'profiles' in report['ads']:
        counts = report['ads']['profiles']
        rows += ['', '新增来源列出筛选后的候选数，各来源之间可能重复。', '',
                 f"兼容版 {counts['Conservative']} 条 · 均衡版 {counts['Balanced']} 条 · 增强版 {counts['Enhanced']} 条"]
    if 'sample_hits' in report['ads']:
        hits = report['ads']['sample_hits']
        rows.append(f"AdGuard 非投票分区抽样 {report['ads']['sample_size']} 个域名，"
                    f"均衡版命中 {hits['Balanced']} 个，增强版命中 {hits['Enhanced']} 个。此结果不代表真实拦截率。")
    return '\n'.join(rows) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', default='osuphi/shadowrocket-startup-ads')
    parser.add_argument('--branch', default='main')
    parser.add_argument('--check-age', action='store_true')
    args = parser.parse_args()
    if args.check_age:
        if expired(json.loads((ROOT / 'SyncStatus.json').read_bytes())):
            raise SystemExit('::error::上游连续至少 3 天未恢复，请查看同步摘要。')
        return
    report = sync(ROOT, args.repository, args.branch, datetime.now(timezone.utc))
    table = summary(report)
    print(table)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as stream:
            stream.write(table)
    for group, item in report.items():
        if item['days']:
            print(f"::warning::{group} 使用已验证快照，第 {item['days']} 天。{item['reason']}")


if __name__ == '__main__':
    main()
