// Поведение страниц: элементы ищем по роли и метке, как их видит пользователь
import { beforeEach, expect, test } from 'vitest';
import { screen, within } from '@testing-library/dom';
import userEvent from '@testing-library/user-event';
import { apiError, json, mockApi, openPage, signIn } from './helpers.js';

beforeEach(() => {
  localStorage.clear();
});

const BOOK = { id: 1, title: 'Dune', author_name: 'Frank Herbert', available_copies: 1 };

test('вход: неверный e-mail — сообщение об ошибке, запрос не отправляется', async () => {
  const fetchMock = mockApi(() => json({}));
  await openPage('login.html', '../js/login-page.js');
  await userEvent.type(screen.getByLabelText('E-mail'), 'не-почта');
  await userEvent.type(screen.getByLabelText('Пароль'), 'Kniga2026');
  await userEvent.click(screen.getByRole('button', { name: 'Войти' }));
  expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'Неверный формат e-mail');
  expect(fetchMock).not.toHaveBeenCalled();
});

test('вход: ответ 401 показан под формой, сессия не создаётся', async () => {
  mockApi(() => apiError(401, 'unauthorized', 'Неверный e-mail или пароль'));
  await openPage('login.html', '../js/login-page.js');
  await userEvent.type(screen.getByLabelText('E-mail'), 'reader1@booknest.test');
  await userEvent.type(screen.getByLabelText('Пароль'), 'Wrong1234');
  await userEvent.click(screen.getByRole('button', { name: 'Войти' }));
  expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'Неверный e-mail или пароль');
  expect(localStorage.getItem('booknest:session')).toBeNull();
});

test('выдача: если книгу уже забрали, видна причина 409, кнопка снова доступна', async () => {
  signIn();
  mockApi((call) => {
    if (call.startsWith('GET /api/v1/books')) return json({ items: [BOOK], total: 1 });
    if (call.startsWith('GET /api/v1/loans')) return json({ items: [], total: 0 });
    return apiError(409, 'conflict', 'Свободных экземпляров нет');
  });
  await openPage('loan.html', '../js/loan-page.js');
  expect(await screen.findByText(/Выдач пока нет/)).toBeTruthy();
  await screen.findByRole('option', { name: /Dune/ });
  await userEvent.selectOptions(screen.getByLabelText(/Книга/), '1');
  const button = screen.getByRole('button', { name: 'Оформить выдачу' });
  await userEvent.click(button);
  expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'Свободных экземпляров нет');
  expect(button.disabled).toBe(false);
});

test('шапка: раздел «Управление» виден только библиотекарю', async () => {
  mockApi(() => json({ items: [], total: 0 }));
  for (const [role, visible] of [['reader', false], ['librarian', true]]) {
    signIn(role);
    await openPage('loan.html', '../js/loan-page.js');
    const nav = within(screen.getByRole('navigation'));
    expect(nav.queryByRole('link', { name: 'Управление' }) !== null).toBe(visible);
  }
});
