// Единственное место, где хранятся токены. Компромисс: localStorage доступен скриптам страницы,
// поэтому при XSS токен можно украсть. Защита: нигде нет innerHTML, access-токен живёт 15 минут.
const KEY = 'booknest:session';

export function getSession() {
  try {
    const data = JSON.parse(localStorage.getItem(KEY));
    return data?.access ? data : null;
  } catch {
    return null;
  }
}

export function setSession(session) {
  localStorage.setItem(KEY, JSON.stringify(session));
}

export function clearSession() {
  localStorage.removeItem(KEY);
}

export const isStaff = (user) => user?.role === 'librarian' || user?.role === 'admin';
