"""Filter public lists as data. Extra editions add exact hosts to the checked base."""
import hashlib
import json
from pathlib import Path
import re

from . import sync_routing as routing

HERE = Path(__file__).resolve().parent
FEEDS = routing.FILTER_URLS
LABELS = {'easylist': 'EasyList', 'china': 'EasyList China',
          'lowe': 'Peter Lowe', 'chengfeng': '乘风'}
MINIMUM = {'easylist': 15000, 'china': 1500, 'lowe': 1000, 'chengfeng': 15}
CONFIRM_ONLY = {'lowe', 'chengfeng'}
ABP = re.compile(r'^\|\|([a-z0-9.-]+)\^$')
EXCEPTION = re.compile(r'^@@(?:\|\||\|?https?://)(?:\*\.)?([a-z0-9.-]+)')
AD = re.compile(r'(?:ads?|adservers?|adserv(?:ices?)?|adcdn|advertising|adclick|admob|adview|'
                r'adimg|adslot|adunit|adtag|adrotator|bannerads?|adtracker|adbox|adgeo|adscdn|'
                r'splashads?|adlog|ads-api|mobads|adapi|adtech|adexchange|admanager|adnetwork|'
                r'adpush|advertisement|adx|advert|adsense|ad-api|ad-delivery|admedia|adtracking|'
                r'adtrack|adstats|adbanner|adshow|adfeed|adroll|adverts|adv)\d*')
TRACKER = re.compile(r'(?:analytics|tracking|pixel|beacon|tracker|trackingpixel|sbeacon)\d*')
EDITIONS = ('Balanced', 'Enhanced')


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def domain(host):
    return ('.' in host and routing.valid_domain(host)
            and re.fullmatch('[a-z]{2,63}', host.rsplit('.', 1)[1]) is not None)


def parse(key, text):
    hits, exceptions = set(), set()
    for line in text.splitlines():
        line = line.strip().lower()
        if not line or line.startswith(('!', '#', '[')):
            continue
        if key == 'lowe':
            parts = line.split()
            if len(parts) != 2 or parts[0] not in ('127.0.0.1', '0.0.0.0'):
                raise routing.SourceError('Invalid hosts format')
            host = parts[1]
        elif line.startswith('@@'):
            # Even a path-scoped exception vetoes a whole-host addition.
            match = EXCEPTION.match(line)
            if match and domain(match[1]):
                exceptions.add(match[1])
            continue
        else:
            match = ABP.fullmatch(line)
            if key == 'chengfeng' and not match:
                match = re.fullmatch(r'\|\|([a-z0-9.-]+)/', line)
            if not match:
                continue
            host = match[1]
        if domain(host):
            hits.add(host)
    return hits, exceptions


def kind(host):
    first, _, rest = host.partition('.')
    if '.' not in rest or re.fullmatch(r'(?:co|com|net|org|edu|gov|ac)\.[a-z]+', rest):
        return None
    if AD.fullmatch(first) and domain(host):
        return 'ad'
    if TRACKER.fullmatch(first) and domain(host):
        return 'tracker'
    return None
    return None


def snapshot(key, text):
    if key != 'lowe':
        titles = {'easylist': 'EasyList', 'china': 'EasyList China', 'chengfeng': '乘风 广告过滤规则'}
        if not text.startswith('[Adblock Plus') or '! Title: ' + titles[key] not in text.splitlines()[:10]:
            raise routing.SourceError('Wrong filter subscription')
    hits, veto = parse(key, text)
    if len(hits) < MINIMUM[key]:
        raise routing.SourceError('Too few eligible input domains')
    if key == 'lowe':
        count = re.search(r'(?m)^# entries:\s*(\d+)', text)
        # Count original hosts rows before excluding the upstream canary.
        rows = sum(bool(line.strip()) and not line.lstrip().startswith('#') for line in text.splitlines())
        if not count or int(count[1]) != rows:
            raise routing.SourceError('Peter Lowe entry count mismatch')
    # Only store evidence that the selector can use, never arbitrary ABP text.
    names = {h for h in hits if kind(h)}
    if key in ('easylist', 'china') and len(veto) < 100:
        raise routing.SourceError('Missing filter exceptions')
    if not names:
        raise routing.SourceError('No recognized candidate hosts')
    if key in CONFIRM_ONLY:
        names = {digest(h) for h in names}
        veto = {digest(h) for h in veto}
    return json.dumps(dict(url=FEEDS[key], source_sha256=digest(text), entries=len(hits),
                           names=sorted(names), exceptions=sorted(veto)), indent=2) + '\n'


def download(key):
    url = FEEDS[key]
    text = routing.fetch(url)
    return None, {key + '.json': snapshot(key, text)}


def suffixes(host):
    parts = host.split('.')
    return ('.'.join(parts[i:]) for i in range(len(parts) - 1))


def select(data, blocked, protected, hashed_exceptions=()):
    balanced, enhanced = {}, {}
    for host in sorted(data['hagezi'] | data['easylist'] | data['china']):
        category = kind(host)
        if not category or host in blocked:
            continue
        if any(s in protected or digest(s) in hashed_exceptions for s in suffixes(host)):
            continue
        sources = [k for k in ('hagezi', 'easylist', 'china') if host in data[k]]
        sources.extend(k for k in sorted(CONFIRM_ONLY) if digest(host) in data[k])
        families = {'easylist' if k == 'china' else k for k in sources}
        if len(families) >= 2 and category == 'ad':
            balanced[host] = sources
        if category == 'ad' or len(families) >= 2:
            enhanced[host] = sources
    return balanced, enhanced


def decode(key, text, previous_count=0):
    try:
        data = json.loads(text)
        names, exceptions = data['names'], data['exceptions']
        if (data['url'] != FEEDS[key] or data['entries'] < MINIMUM[key]
                or not names or len(names) * 2 < previous_count
                or not isinstance(names, list) or not isinstance(exceptions, list)
                or not all(isinstance(h, str) for h in names + exceptions)
                or not re.fullmatch('[a-f0-9]{64}', data['source_sha256'])
                or (key in ('easylist', 'china') and len(exceptions) < 100)):
            raise ValueError
        if key in CONFIRM_ONLY:
            if not all(re.fullmatch('[a-f0-9]{64}', h) for h in names + exceptions):
                raise ValueError
        elif not all(kind(h) for h in names) or not all(domain(h) for h in exceptions):
            raise ValueError
        return data
    except (KeyError, TypeError, ValueError) as error:
        raise routing.SourceError('Invalid or truncated filter snapshot') from error


def additions(config, lists, policy, module_hosts, raw_ads, feeds):
    blocked = set(module_hosts) | set(policy['protected_test_hosts'])
    blocked.update(case['host'] for case in policy['test_cases'])
    protected = set(policy['protected_suffixes']) | set(policy['excluded_shared_suffixes'])
    protected.update(policy['extra_ad_exceptions'])
    # Keep all explicit services, exact destinations and existing ad families.
    # China is the final geographic fallback; its broad suffixes include .cn.
    for atom, _, origin in routing.expand(config, lists):
        if atom[0] == 'DOMAIN':
            blocked.add(atom[1])
        elif atom[0] == 'DOMAIN-SUFFIX' and origin != 'China':
            protected.add(atom[1])
    hashed = set()
    data = {'hagezi': {h for h in raw_ads.splitlines() if kind(h)}}
    for name, item in feeds.items():
        data[name] = set(item['names'])
        (hashed if name in CONFIRM_ONLY else protected).update(item['exceptions'])
    result = select(data, blocked, protected, hashed)
    # Apply functional-label exclusions only to the candidates, never modify the base.
    labels = set(policy['ad_protected_first_labels'])
    for entries in result:
        for host in list(entries):
            if set(host.split('.')) & labels:
                del entries[host]
    return result


def build(folder, repo, module_hosts, raw_ads, feeds):
    policy = json.loads((HERE / 'policy.json').read_bytes())
    config = (folder / 'Shadowrocket-Precision.conf').read_text(encoding='utf8')
    lists = {name: routing.parse_bm7((folder / 'lists' / (name + '.list')).read_text(encoding='utf8'))
             for name in routing.SOURCES}
    base = routing.parse_bm7((folder / 'ads/ConservativeAds.list').read_text(encoding='utf8'))
    versions = additions(config, {**lists, 'ConservativeAds': base}, policy, module_hosts, raw_ads, feeds)
    if not versions[0].keys() < versions[1].keys() or not versions[0]:
        raise ValueError('Expected distinct and strictly nested ad profiles')
    report = {'Conservative': {'rules': len(base)}}
    for edition, entries in zip(EDITIONS, versions):
        name = edition + 'Ads'
        filename = 'Shadowrocket-' + edition + '.conf'
        variant = (config.replace('Shadowrocket-Precision.conf', filename)
                   .replace('ConservativeAds.list', name + '.list')
                   .replace('compatibility-first routing', edition + ' routing')
                   .replace('conservative exact-endpoint subset of HaGeZi Multi LIGHT, not the complete list.',
                            'verified base plus exact hosts. See routing/Profiles.json.')
                   .replace('# Conservative ad endpoints;', '# ' + edition + ' ad endpoints;'))
        if variant.count('/' + filename) != 1 or variant.count('/' + name + '.list') != 1:
            raise ValueError('Wrong update URL or ad list for ' + edition)
        atoms = base + [('DOMAIN', h) for h in entries]
        validation = routing.validate(variant, {**lists, name: atoms}, policy, repo, module_hosts, name)
        content = '\n'.join([
            '# Precision v3 / ' + edition + ' / GPL-3.0',
            '# Filtered and combined by osuphi. HaGeZi, The EasyList authors (https://easylist.to/), EasyList China.',
            '# Corroboration: Peter Lowe and xinggsf. See routing/README.md and routing/Profiles.json.',
            *[','.join(atom) for atom in atoms], ''])
        (folder / filename).write_bytes(variant.encode())
        (folder / 'ads' / (name + '.list')).write_bytes(content.encode())
        report[edition] = dict(rules=len(atoms), config_sha256=digest(variant), ads_sha256=digest(content),
                               route_cases_passed=validation['route_cases_passed'],
                               module_hosts_checked=validation['module_hosts_checked'],
                               functional_hosts_protected=validation['functional_hosts_protected'],
                               added=entries)
    (folder / 'Profiles.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
    return report
