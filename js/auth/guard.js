import { getSession, clearSession, isStaff } from './session.js';

// Адрес возврата берётся из URL, поэтому разрешаем только страницы нашего сайта
export function safeNext(value) {
  return /^[a-z]+\.html(\?[\w=&%-]*)?$/.test(value ?? '') ? value : 'index.html';
}

export function goToLogin(reason = '') {
  clearSession();
  const page = location.pathname.split('/').pop() || 'index.html';
  const params = new URLSearchParams({ next: page + location.search });
  if (reason) params.set('reason', reason);
  location.assign(`login.html?${params}`);
}

// Защита страницы. Это только удобство: настоящая проверка прав выполняется на сервере
export function requireAuth({ staff = false } = {}) {
  const session = getSession();
  if (!session) {
    goToLogin();
    return null;
  }
  if (staff && !isStaff(session.user)) {
    location.replace('index.html');
    return null;
  }
  return session.user;
}
