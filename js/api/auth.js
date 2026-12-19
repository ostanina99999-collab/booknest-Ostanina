import { api } from './backend.js';
import { setSession, clearSession } from '../auth/session.js';

export async function login(email, password) {
  const tokens = await api('/auth/token', {
    method: 'POST',
    form: { username: email, password },
    auth: false,
  });
  const session = { access: tokens.access_token, refresh: tokens.refresh_token, user: null };
  setSession(session);
  const user = await api('/auth/me');
  setSession({ ...session, user });
  return user;
}

export function register(data) {
  return api('/auth/register', { method: 'POST', body: data, auth: false });
}

export function logout() {
  clearSession();
  location.assign('index.html');
}
