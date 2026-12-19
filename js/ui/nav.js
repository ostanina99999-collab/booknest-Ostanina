import { getSession, isStaff } from '../auth/session.js';
import { logout } from '../api/auth.js';
import { el } from './dom.js';

// Шапка зависит от того, кто вошёл: недоступные разделы не показываются
export function renderNav() {
  const list = document.querySelector('.site-header ul');
  const user = getSession()?.user;
  if (!user) {
    const item = el('li');
    item.append(el('a', 'Войти', { href: 'login.html' }));
    list.append(item);
    return;
  }
  if (isStaff(user)) {
    const item = el('li');
    const link = el('a', 'Управление', { href: 'manage.html' });
    if (location.pathname.endsWith('manage.html')) link.setAttribute('aria-current', 'page');
    item.append(link);
    list.append(item);
  }
  const item = el('li', undefined, { class: 'user' });
  const button = el('button', 'Выйти', { type: 'button', class: 'btn btn--ghost' });
  button.addEventListener('click', logout);
  item.append(el('span', user.email), button);
  list.append(item);
}
