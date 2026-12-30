const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../src/core/storefront-navigation.ts'), 'utf8');
const code = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 } }).outputText;
const scope = { exports: {} };
vm.runInNewContext(code, scope);
const target = scope.exports.storefrontNavigationTarget;

test('explicit shopping navigation works in English, Roman Urdu and Urdu', () => {
  assert.equal(target('show my cart'), 'cart');
  assert.equal(target('cart dikhao'), 'cart');
  assert.equal(target('کارٹ دکھاؤ'), 'cart');
  assert.equal(target('open checkout'), 'checkout');
  assert.equal(target('checkout kholo'), 'checkout');
  assert.equal(target('continue shopping'), 'home');
});

test('cart mutation requests stay in the confirmed backend flow', () => {
  for (const text of ['add to cart', 'cart mein daal do', 'buy this', 'what is in stock?']) {
    assert.equal(target(text), null);
  }
});
