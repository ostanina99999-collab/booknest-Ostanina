// Проверка без браузера и без интернета: node check.mjs
// Сеть подменена: globalThis.fetch возвращает заранее заданные ответы.
import assert from 'node:assert/strict';
import {
  buildQueryString, buildSearchParams, isQueryTooShort, totalPages, getViewState, toggleWish, isWished,
  DEFAULT_FILTERS,
} from './js/lib/books.js';
import { errorMessage } from './js/lib/errors.js';
import { debounce } from './js/lib/debounce.js';
import { request, ApiError } from './js/api/client.js';
import { searchBooks, getBook } from './js/api/books.js';

let passed = 0;
async function check(name, fn) {
  await fn();
  passed += 1;
  console.log(`ok  ${name}`);
}

function mockFetch(handler) {
  globalThis.fetch = async (url, options) => handler(new URL(url), options);
}
const json = (data, status = 200) => ({ ok: status < 400, status, json: async () => data });

await check('запрос: пусто -> подборка по умолчанию', () => {
  assert.equal(buildQueryString(DEFAULT_FILTERS), 'subject:fiction');
});
await check('запрос: текст + жанр + электронные версии', () => {
  const q = buildQueryString({ query: 'dune', genre: 'scifi', onlyEbooks: true });
  assert.equal(q, 'dune subject:"science fiction" has_fulltext:true');
});
await check('запрос: служебные символы вырезаются', () => {
  assert.equal(buildQueryString({ ...DEFAULT_FILTERS, query: 'a:"b"(c)' }), 'a b c');
});
await check('минимальная длина запроса', () => {
  assert.equal(isQueryTooShort(''), false);
  assert.equal(isQueryTooShort(' a '), true);
  assert.equal(isQueryTooShort('ab'), false);
});
await check('параметры поиска: лимит 20, сортировка по релевантности не передаётся', () => {
  const p = buildSearchParams(DEFAULT_FILTERS, 3);
  assert.equal(p.limit, 20);
  assert.equal(p.page, 3);
  assert.equal(p.sort, '');
});
await check('число страниц', () => {
  assert.equal(totalPages(0), 1);
  assert.equal(totalPages(20), 1);
  assert.equal(totalPages(21), 2);
  assert.equal(totalPages(999999), 50);
});
await check('ровно одно из четырёх состояний', () => {
  const items = [{ id: 'OL1W' }];
  assert.equal(getViewState({ loading: true, error: new Error('x'), items }), 'loading');
  assert.equal(getViewState({ loading: false, error: new Error('x'), items }), 'error');
  assert.equal(getViewState({ loading: false, error: null, items: [] }), 'empty');
  assert.equal(getViewState({ loading: false, error: null, items }), 'success');
});
await check('список желаемого: добавление и удаление, исходный массив не меняется', () => {
  const book = { id: 'OL1W', title: 'T', author: 'A', cover: 'c.jpg', rating: 4 };
  const list = [];
  const added = toggleWish(list, book);
  assert.equal(list.length, 0);
  assert.deepEqual(added, [{ id: 'OL1W', title: 'T', author: 'A', cover: 'c.jpg' }]);
  assert.equal(isWished(added, 'OL1W'), true);
  assert.equal(toggleWish(added, book).length, 0);
});
await check('сообщения об ошибках различаются по типу сбоя', () => {
  const messages = new Set([
    errorMessage(new ApiError('', { kind: 'network' })),
    errorMessage(new ApiError('', { status: 404, kind: 'client' })),
    errorMessage(new ApiError('', { status: 429, kind: 'client' })),
    errorMessage(new ApiError('', { status: 400, kind: 'client' })),
    errorMessage(new ApiError('', { status: 503, kind: 'server' })),
    errorMessage(new ApiError('', { kind: 'parse' })),
  ]);
  assert.equal(messages.size, 6);
});

await check('debounce: 5 быстрых вызовов -> 1 запуск', async () => {
  let calls = 0;
  const fn = debounce(() => { calls += 1; }, 30);
  for (let i = 0; i < 5; i += 1) fn();
  await new Promise((r) => setTimeout(r, 80));
  assert.equal(calls, 1);
});

await check('client: 404 -> ApiError(status 404), fetch сам не бросает', async () => {
  mockFetch(() => json({}, 404));
  await assert.rejects(request('/x'), (e) => e instanceof ApiError && e.status === 404 && e.kind === 'client');
});
await check('client: 500 -> kind server', async () => {
  mockFetch(() => json({}, 500));
  await assert.rejects(request('/x'), (e) => e.kind === 'server' && e.status === 500);
});
await check('client: нет сети -> kind network', async () => {
  mockFetch(() => { throw new TypeError('Failed to fetch'); });
  await assert.rejects(request('/x'), (e) => e instanceof ApiError && e.kind === 'network');
});
await check('client: не JSON -> kind parse', async () => {
  mockFetch(() => ({ ok: true, status: 200, json: async () => { throw new SyntaxError('bad'); } }));
  await assert.rejects(request('/x'), (e) => e.kind === 'parse');
});
await check('client: отмена -> AbortError, а не ApiError', async () => {
  mockFetch((url, { signal }) => new Promise((_, reject) => {
    signal.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')));
  }));
  const controller = new AbortController();
  const promise = request('/x', {}, { signal: controller.signal });
  controller.abort();
  await assert.rejects(promise, (e) => e.name === 'AbortError' && !(e instanceof ApiError));
});
await check('client: пустые параметры не попадают в адрес', async () => {
  let seen;
  mockFetch((url) => { seen = url; return json({}); });
  await request('/search.json', { q: 'dune', sort: '', page: 2 });
  assert.equal(seen.search, '?q=dune&page=2');
});

await check('searchBooks: разбор ответа', async () => {
  mockFetch(() => json({
    numFound: 41,
    docs: [
      { key: '/works/OL1W', title: 'Dune', author_name: ['Frank Herbert'], first_publish_year: 1965, cover_i: 77, ratings_average: 4.2567, ebook_access: 'borrowable' },
      { key: '/works/OL2W' },
    ],
  }));
  const r = await searchBooks(DEFAULT_FILTERS, 1);
  assert.equal(r.total, 41);
  assert.deepEqual(r.items[0], {
    id: 'OL1W', title: 'Dune', author: 'Frank Herbert', year: 1965, rating: 4.3,
    cover: 'https://covers.openlibrary.org/b/id/77-M.jpg', hasEbook: true,
  });
  assert.equal(r.items[1].author, 'Автор не указан');
  assert.equal(r.items[1].cover, 'images/no-cover.svg');
});
await check('getBook: 3 независимых запроса параллельно, сбой автора не ломает страницу', async () => {
  const urls = [];
  mockFetch((url) => {
    urls.push(url.pathname);
    if (url.pathname === '/works/OL1W.json') {
      return json({ title: 'Dune', description: { value: 'Text' }, authors: [{ author: { key: '/authors/OL9A' } }], covers: [5] });
    }
    if (url.pathname === '/authors/OL9A.json') return json({}, 500);
    return json({ summary: { average: 4.04, count: 12 } });
  });
  const book = await getBook('OL1W');
  assert.equal(urls.length, 3);
  assert.equal(book.description, 'Text');
  assert.deepEqual(book.authors, []);
  assert.equal(book.rating, 4);
  assert.equal(book.ratingsCount, 12);
});
await check('getBook: неизвестная книга -> 404', async () => {
  mockFetch(() => json({}, 404));
  await assert.rejects(getBook('OL999W'), (e) => e.status === 404);
});
await check('getBook: некорректный id отсекается без запроса', async () => {
  let called = false;
  mockFetch(() => { called = true; return json({}); });
  await assert.rejects(getBook('../etc'), (e) => e.status === 404);
  assert.equal(called, false);
});

console.log(`\nПройдено проверок: ${passed}`);
