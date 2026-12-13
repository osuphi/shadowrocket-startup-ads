// Test both local subscriptions and provider-only subscriptions without network access.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const editions = ['Conservative', 'Balanced', 'Enhanced'];
const scripts = editions.map(edition => {
  const suffix = edition === 'Conservative' ? '' : '-' + edition;
  const source = fs.readFileSync(__dirname + '/Desktop-Routing' + suffix + '.js', 'utf8');
  return vm.runInNewContext(source + '\nmain');
});
for (const subscription of [
  { proxies: [{ name: 'HK 1', type: 'ss' }] },
  { 'proxy-providers': { demo: { type: 'file', path: 'demo.yaml' } } },
]) {
  let current = subscription;
  let original, extended;
  for (const i of [0, 1, 2, 0]) {
    current = scripts[i](current);
    const providers = current['rule-providers'];
    const name = editions[i] + 'Ads';
    assert.equal(Object.keys(providers).length, 25);
    const ads = Object.keys(providers).filter(key => providers[key].url.includes('/ads/'));
    assert.equal(ads.length, 1);
    assert.ok(providers[ads[0]].url.endsWith('/ads/' + name + '.list'));
    assert.ok(providers[ads[0]].path.endsWith('/' + name + '.list'));
    assert.ok(current.rules.some(line => line.startsWith('RULE-SET,' + ads[0] + ',')));
    const normalized = JSON.stringify(current).replaceAll(name, 'ConservativeAds');
    if (i === 0) {
      original ??= normalized;
      assert.equal(normalized, original);
      assert.ok(!current.rules.some(line => line.startsWith('DOMAIN-SUFFIX,netflix.com,')));
    } else {
      extended ??= normalized;
      assert.equal(normalized, extended);
      const base = JSON.parse(original);
      const actual = JSON.parse(normalized);
      assert.deepEqual(actual.rules.slice(0, base.rules.length - 2), base.rules.slice(0, -2));
      assert.deepEqual(actual.rules.slice(-2), base.rules.slice(-2));
      assert.ok(actual.rules.includes('DOMAIN-SUFFIX,netflix.com,精细分流 · Netflix'));
      assert.ok(actual.rules.includes('DOMAIN-SUFFIX,t.me,精细分流 · Telegram'));
      assert.deepEqual(actual['rule-providers'], base['rule-providers']);
    }
    assert.equal(JSON.stringify(scripts[i](current)), JSON.stringify(current));
  }
}
console.log('Desktop edition switching and idempotence passed');
