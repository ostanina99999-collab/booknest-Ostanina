import { readFileSync } from 'node:fs';
import { vi } from 'vitest';

// Загружает настоящую разметку страницы и запускает её скрипт
export async function openPage(file, script) {
  const html = readFileSync(file, 'utf8');
  document.body.innerHTML = html.slice(html.indexOf('<body>') + 6, html.indexOf('<script'));
  vi.resetModules();
  await import(/* @vite-ignore */ script);
}

export const json = (data, status = 200) => new Response(JSON.stringify(data), { status });

export const apiError = (status, code, message, details = {}) =>
  json({ code, message, details, request_id: 'req-1' }, status);

// handler получает метод, путь и параметры запроса; каждый вызов запоминается
export function mockApi(handler) {
  const fetchMock = vi.fn(async (url, options = {}) => handler(`${options.method} ${url}`, options));
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

export function signIn(role = 'reader') {
  const user = { id: 3, email: 'reader1@booknest.test', role };
  localStorage.setItem('booknest:session', JSON.stringify({ access: 'old', refresh: 'r1', user }));
}
