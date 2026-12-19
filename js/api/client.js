// Единственное место, где вызывается fetch: здесь добавляется токен и обрабатываются ошибки.
import { getSession, setSession } from '../auth/session.js';
import { goToLogin } from '../auth/guard.js';

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api/v1';

// kind: 'network' — нет связи, 'client' — 4xx, 'server' — 5xx, 'parse' — ответ не JSON
export class ApiError extends Error {
  constructor(message, { status = 0, kind = 'client', code = '', details = {}, requestId = '' } = {}) {
    super(message);
    Object.assign(this, { name: 'ApiError', status, kind, code, details, requestId });
  }
}

function buildUrl(path, params) {
  const clean = Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '' && v !== false);
  const query = new URLSearchParams(clean.map(([key, value]) => [key, String(value)])).toString();
  return BASE_URL + path + (query && `?${query}`);
}

async function send(path, { method = 'GET', params = {}, body, form, signal, auth = true }) {
  const headers = {};
  const session = getSession();
  if (auth && session) headers.Authorization = `Bearer ${session.access}`;
  if (body) headers['Content-Type'] = 'application/json';
  try {
    return await fetch(buildUrl(path, params), {
      method,
      headers,
      signal,
      body: form ? new URLSearchParams(form) : body && JSON.stringify(body),
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error; // отмена — не ошибка интерфейса
    throw new ApiError('Нет соединения с сервером', { kind: 'network' });
  }
}

let refreshing = null;

// Несколько запросов могут получить 401 одновременно: обновление выполняется одно на всех
function refreshAccess() {
  refreshing ??= (async () => {
    const session = getSession();
    if (!session?.refresh) return false;
    const response = await send('/auth/refresh', {
      method: 'POST',
      body: { refresh_token: session.refresh },
      auth: false,
    });
    if (response.status === 401) return false;
    if (!response.ok) throw await toError(response); // сервер сломан, но сессия ещё может быть жива
    setSession({ ...session, access: (await response.json()).access_token });
    return true;
  })().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

async function toError(response) {
  const body = await response.json().catch(() => null);
  return new ApiError(body?.message || `HTTP ${response.status}`, {
    status: response.status,
    kind: response.status >= 500 ? 'server' : 'client',
    code: body?.code,
    details: body?.details,
    requestId: body?.request_id,
  });
}

export async function request(path, options = {}) {
  let response = await send(path, options);

  // Access-токен истёк: одна попытка обновить его и повторить исходный запрос
  if (response.status === 401 && options.auth !== false) {
    if (await refreshAccess()) response = await send(path, options);
    if (response.status === 401) goToLogin(getSession() ? 'expired' : '');
  }

  // fetch НЕ бросает исключение при 404 или 500, поэтому проверяем response.ok сами
  if (!response.ok) throw await toError(response);
  if (response.status === 204) return null;

  try {
    return await response.json();
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new ApiError('Ответ не является JSON', { status: response.status, kind: 'parse' });
  }
}
