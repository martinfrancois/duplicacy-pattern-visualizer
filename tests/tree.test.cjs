// Run with: node --test tests/tree.test.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

async function render(text) {
    const entries = [];
    const document = {
        getElementById: () => ({ appendChild() {} }),
        createElement: () => ({
            addEventListener() {},
            appendChild(child) {
                if (child.className) entries.push([child.className, child.textContent]);
            },
        }),
    };
    const fetch = async () => ({ ok: true, text: async () => text });
    await vm.runInNewContext(script, { document, fetch });
    return entries.sort();
}

test('directory markers do not add files, even for an empty folder', async () => {
    assert.deepEqual(await render('data/\ndata/empty/\ndata//one.txt\n'), [
        ['file', 'one.txt'], ['folder', 'data'], ['folder', 'empty'],
    ]);
});

test('CRLF and inherited property names are ordinary paths', async () => {
    assert.deepEqual(await render('constructor/\r\nconstructor/toString\r\nvalueOf\r\n'), [
        ['file', 'toString'], ['file', 'valueOf'], ['folder', 'constructor'],
    ]);
});

for (const [failure, fetch] of [
    ['HTTP 404', async () => ({ ok: false, status: 404, text: async () => '</html>' })],
    ['network failure', async () => { throw new TypeError('Failed to fetch'); }],
]) {
    test(`shows recovery instructions instead of a tree on ${failure}`, async () => {
        const explorer = { textContent: '' };
        const document = { getElementById: () => explorer };
        await vm.runInNewContext(script, { document, fetch });
        assert.match(explorer.textContent, /output\.txt/);
        assert.match(explorer.textContent, /HTTP server/);
        if (failure === 'HTTP 404') assert.match(explorer.textContent, /404/);
    });
}
