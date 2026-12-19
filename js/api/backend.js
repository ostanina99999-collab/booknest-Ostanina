// Единственное место обращения к собственному API: здесь же добавляется токен.
import { API_URL } from '../config.js';
import { ApiError } from './client.js';
import { getSession } from '../auth/session.js';
import { goToLogin } from '../auth/guard.js';

function detailText(body) {
  if (typeof body?.detail === 'string') return body.detail;
  // Ошибки валидации Pydantic приходят списком
  if (Array.isArray(body?.detail)) return body.detail.map((item) => item.msg).join('; ');
  return '';
}

export async function api(path, { method = 'GET', params = {}, body, form, signal, auth = true } = {}) {
  const url = new URL(API_URL + path);
  for (const [key, value] of Object.entries(params)) {
    if (value !== '' && value !== null && value !== undefined) url.searchParams.set(key, value);
  }

  const headers = {};
  const session = getSession();
  if (auth && session) headers.Authorization = `Bearer ${session.access}`;
  if (body) headers['Content-Type'] = 'application/json';

  let response;
  try {
    response = await fetch(url, {
      method,
      headers,
      signal,
      body: form ? new URLSearchParams(form) : body && JSON.stringify(body),
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new ApiError('Нет соединения с сервером', { kind: 'network' });
  }

  if (response.status === 401 && auth) goToLogin('expired');
  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(detailText(data) || `HTTP ${response.status}`, {
      status: response.status,
      kind: response.status >= 500 ? 'server' : 'client',
    });
  }
  return data;
}
