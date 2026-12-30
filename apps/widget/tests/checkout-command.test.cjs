const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../src/core/checkout-command.ts'), 'utf8');
const code = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 } }).outputText;
const scope = { exports: {} };
vm.runInNewContext(code, scope);
const parse = scope.exports.parseCheckoutCommand;

test('checkout fields and final commands are explicit', () => {
  assert.equal(parse('my name is Ali Khan').field, 'customerName');
  assert.equal(parse('phone number is 03001234567').field, 'customerPhone');
  assert.equal(parse('city Lahore').field, 'deliveryCity');
  assert.equal(parse('address House 1 Lahore').field, 'deliveryAddress');
  assert.equal(parse('میرا نام علی خان').field, 'customerName');
  assert.equal(parse('place order').kind, 'review');
  assert.equal(parse('confirm order').kind, 'confirm');
  assert.equal(parse('buy this'), null);
});
