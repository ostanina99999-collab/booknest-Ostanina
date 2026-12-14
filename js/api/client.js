// Единственное место, где вызывается fetch. Остальной код работает только через request().

export const BASE_URL = 'https://openlibrary.org';
export const COVERS_URL = 'https://covers.openlibrary.org';

// kind: 'network' — нет связи, 'client' — код 4xx, 'server' — код 5xx, 'parse' — ответ не JSON
export class ApiError extends Error {
  constructor(message, { status = 0, kind = 'client' } = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.kind = kind;
  }
}

function isAbort(error) {
  return error instanceof Error && error.name === 'AbortError';
}

export async function request(path, params = {}, { signal } = {}) {
  const url = new URL(path, BASE_URL);

  // Пустые параметры в адрес не попадают
  const clean = Object.entries(params).filter(
    ([, value]) => value !== undefined && value !== null && value !== '',
  );
  url.search = new URLSearchParams(clean.map(([key, value]) => [key, String(value)])).toString();

  let response;
  try {
    response = await fetch(url, { signal });
  } catch (error) {
    if (isAbort(error)) throw error; // отмена — не ошибка интерфейса
    throw new ApiError('Сетевая ошибка', { kind: 'network' });
  }

  // fetch НЕ бросает исключение при 404 или 500, поэтому проверяем response.ok сами
  if (!response.ok) {
    throw new ApiError(`HTTP ${response.status}`, {
      status: response.status,
      kind: response.status >= 500 ? 'server' : 'client',
    });
  }

  try {
    return await response.json();
  } catch (error) {
    if (isAbort(error)) throw error;
    throw new ApiError('Ответ не является JSON', { status: response.status, kind: 'parse' });
  }
}
