import { beforeEach, expect, test, vi } from 'vitest';
import { apiError, json, mockApi, signIn } from './helpers.js';

vi.mock('../js/auth/guard.js', () => ({ goToLogin: vi.fn() }));
import { goToLogin } from '../js/auth/guard.js';
import { request, ApiError } from '../js/api/client.js';

beforeEach(() => {
  localStorage.clear();
  vi.clearAllMocks();
});

const bearer = (options) => options.headers.Authorization;

test('истёкший токен: одно обновление на все запросы и повтор исходных', async () => {
  signIn();
  const fetchMock = mockApi((call, options) => {
    if (call === 'POST /api/v1/auth/refresh') return json({ access_token: 'new' });
    return bearer(options) === 'Bearer new' ? json({ ok: true }) : apiError(401, 'unauthorized', '');
  });
  await expect(Promise.all([request('/loans'), request('/books')])).resolves.toEqual([{ ok: true }, { ok: true }]);
  const refreshes = fetchMock.mock.calls.filter(([url]) => url.endsWith('/auth/refresh'));
  expect(refreshes).toHaveLength(1);
  expect(goToLogin).not.toHaveBeenCalled();
});

test('refresh-токен тоже истёк: переход на вход, без бесконечных попыток', async () => {
  signIn();
  const fetchMock = mockApi(() => apiError(401, 'unauthorized', ''));
  await expect(request('/loans')).rejects.toMatchObject({ status: 401 });
  expect(fetchMock).toHaveBeenCalledTimes(2); // исходный запрос и одна попытка обновления
  expect(goToLogin).toHaveBeenCalledWith('expired');
});

test('ошибка API превращается в ApiError с кодом и request_id', async () => {
  mockApi(() => apiError(409, 'conflict', 'Свободных экземпляров нет'));
  const error = await request('/loans', { method: 'POST', body: { book_id: 1 } }).catch((e) => e);
  expect(error).toBeInstanceOf(ApiError);
  expect(error).toMatchObject({ status: 409, code: 'conflict', requestId: 'req-1', kind: 'client' });
});

test('нет сети и не JSON различаются, отмена не считается ошибкой API', async () => {
  mockApi(() => Promise.reject(new TypeError('Failed to fetch')));
  await expect(request('/books')).rejects.toMatchObject({ kind: 'network' });
  mockApi(() => new Response('<html>'));
  await expect(request('/books')).rejects.toMatchObject({ kind: 'parse' });
  mockApi(() => Promise.reject(new DOMException('Aborted', 'AbortError')));
  await expect(request('/books')).rejects.toMatchObject({ name: 'AbortError' });
});

test('пустые параметры не попадают в адрес', async () => {
  const fetchMock = mockApi(() => json({}));
  await request('/books', { params: { q: 'dune', genre: '', available_only: false, page: 2 } });
  expect(fetchMock.mock.calls[0][0]).toBe('/api/v1/books?q=dune&page=2');
});
