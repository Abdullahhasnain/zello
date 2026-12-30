const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../src/core/cart-edit-command.ts'), 'utf8');
const code = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 } }).outputText;
const scope = { exports: {} };
vm.runInNewContext(code, scope);
const parse = scope.exports.parseCartEditCommand;

test('cart edits require an item and bounded quantity', () => {
  assert.equal(parse('remove'), null);
  assert.equal(parse('set Kurta quantity to 0'), null);
  assert.equal(parse('set Kurta quantity to 21'), null);
  assert.equal(parse('add Kurta to cart'), null);
  assert.equal(parse('remove Kurta from cart').productName, 'Kurta');
  assert.equal(parse('set Kurta quantity to 2').quantity, 2);
});
