import { login, register } from './api/auth.js';
import { safeNext } from './auth/guard.js';
import { toLoginMessage } from './lib/errors.js';
import { validateLogin, validateRegister } from './lib/validate.js';
import { onSubmit, showMessage } from './ui/dom.js';
import { renderNav } from './ui/nav.js';

renderNav();

const params = new URLSearchParams(location.search);
const next = safeNext(params.get('next'));
if (params.get('reason') === 'expired') {
  showMessage(document.querySelector('#notice'), 'Сессия истекла. Войдите снова.');
}

onSubmit(
  document.querySelector('#login-form'),
  validateLogin,
  async ({ email, password }) => {
    await login(email, password);
    location.assign(next);
  },
  toLoginMessage,
);

onSubmit(
  document.querySelector('#register-form'),
  validateRegister,
  async (data) => {
    await register(data);
    await login(data.email, data.password);
    location.assign(next);
  },
  toLoginMessage,
);
