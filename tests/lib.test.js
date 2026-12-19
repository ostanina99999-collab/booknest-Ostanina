import { expect, test, vi } from 'vitest';
import { buildSearchParams, DEFAULT_FILTERS, getViewState, isQueryTooShort, toggleWish, totalPages } from '../js/lib/books.js';
import { debounce } from '../js/lib/debounce.js';
import { toLoginMessage, toUserMessage } from '../js/lib/errors.js';
import { validateBook, validateRegister } from '../js/lib/validate.js';

// safeNext не зависит от страницы, поэтому проверяется здесь же
import { safeNext } from '../js/auth/guard.js';

test('фильтры превращаются в параметры API', () => {
  const filters = { ...DEFAULT_FILTERS, query: ' dune ', genre: 'scifi', onlyAvailable: true };
  expect(buildSearchParams(filters, 2)).toEqual({
    q: 'dune', genre: 'scifi', sort: 'title', available_only: true, page: 2, size: 12,
  });
  expect(isQueryTooShort('a')).toBe(true);
  expect(isQueryTooShort('')).toBe(false);
});

test('число страниц и ровно одно из четырёх состояний', () => {
  expect([0, 12, 13, 30].map(totalPages)).toEqual([1, 1, 2, 3]);
  const items = [{ id: 1 }];
  expect(getViewState({ loading: true, error: {}, items })).toBe('loading');
  expect(getViewState({ loading: false, error: {}, items })).toBe('error');
  expect(getViewState({ loading: false, error: null, items: [] })).toBe('empty');
  expect(getViewState({ loading: false, error: null, items })).toBe('success');
});

test('список желаемого не меняет исходный массив', () => {
  const list = [];
  const added = toggleWish(list, { id: 1, title: 'Dune', author_name: 'Frank Herbert' });
  expect(list).toEqual([]);
  expect(added).toEqual([{ id: 1, title: 'Dune', author: 'Frank Herbert' }]);
  expect(toggleWish(added, { id: 1 })).toEqual([]);
});

test('debounce: пять быстрых вызовов — один запуск', () => {
  vi.useFakeTimers();
  const fn = vi.fn();
  const debounced = debounce(fn, 350);
  for (let i = 0; i < 5; i += 1) debounced();
  vi.advanceTimersByTime(350);
  expect(fn).toHaveBeenCalledTimes(1);
  vi.useRealTimers();
});

test('сообщения об ошибках различаются и называют поле', () => {
  expect(toUserMessage({ kind: 'network' })).toMatch(/Нет соединения/);
  expect(toUserMessage({ code: 'conflict', message: 'Свободных экземпляров нет' })).toBe('Свободных экземпляров нет');
  expect(toUserMessage({ code: 'internal_error', kind: 'server', requestId: 'abc' })).toMatch(/Код обращения: abc/);
  const details = { fields: [{ field: 'isbn', message: 'Неверная контрольная цифра ISBN' }] };
  expect(toUserMessage({ code: 'validation_error', details })).toBe('ISBN: Неверная контрольная цифра ISBN');
  expect(toLoginMessage({ status: 401, message: 'Неверный e-mail или пароль' })).toBe('Неверный e-mail или пароль');
});

test('проверки форм', () => {
  const user = { full_name: 'Айша', email: 'a@b.kz', password: 'Kniga2026' };
  expect(validateRegister(user)).toBe('');
  expect(validateRegister({ ...user, password: 'onlyletters' })).toMatch(/буквы и цифры/);
  expect(validateBook({ title: 'X', isbn: '123', author_id: '1', year: '2000', total_copies: '1' })).toMatch(/13 цифр/);
});

test('адрес возврата после входа — только страницы сайта', () => {
  expect(safeNext('loan.html?book=3')).toBe('loan.html?book=3');
  for (const bad of ['https://evil.example', '//evil.example', 'javascript:alert(1)', null]) {
    expect(safeNext(bad)).toBe('index.html');
  }
});
