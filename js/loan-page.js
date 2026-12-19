import { createLoan, getBooks, getLoans, returnLoan } from './api/library.js';
import { requireAuth } from './auth/guard.js';
import { isStaff } from './auth/session.js';
import { toUserMessage } from './lib/errors.js';
import { el, onSubmit, renderPanel, showMessage, table } from './ui/dom.js';
import { renderNav } from './ui/nav.js';

const user = requireAuth();
const form = document.querySelector('#loan-form');
const list = document.querySelector('#loans');
const message = document.querySelector('#loans-message');
const wanted = new URLSearchParams(location.search).get('book');

const isoDay = (shift) => {
  const day = new Date();
  day.setDate(day.getDate() + shift);
  return day.toLocaleDateString('sv'); // ГГГГ-ММ-ДД по местному времени
};
const ruDay = (iso) => iso.split('-').reverse().join('.');

function status(loan) {
  if (loan.returned_at) return `Возвращена ${ruDay(loan.returned_at)}`;
  return loan.due_at < isoDay(0) ? 'Просрочена' : 'На руках';
}

function returnButton(loan) {
  if (loan.returned_at) return '';
  const button = el('button', 'Вернуть', { type: 'button', class: 'btn', 'aria-label': `Вернуть «${loan.book.title}»` });
  button.addEventListener('click', async () => {
    button.disabled = true;
    try {
      await returnLoan(loan.id);
      showMessage(message, '');
    } catch (error) {
      showMessage(message, toUserMessage(error));
    }
    await refresh();
  });
  return button;
}

async function loadLoans() {
  renderPanel(list, { loading: true });
  try {
    const { items, total } = await getLoans({ size: 100 });
    const staff = isStaff(user);
    renderPanel(list, {
      items,
      emptyText: 'Выдач пока нет. Выберите книгу в форме выше.',
      draw: () =>
        table(
          `Всего выдач: ${total}`,
          ['№', 'Книга', ...(staff ? ['Читатель'] : []), 'Выдана', 'Вернуть до', 'Статус', ''],
          items.map((loan) => [
            String(loan.id),
            loan.book.title,
            ...(staff ? [loan.user_email] : []),
            ruDay(loan.loaned_at),
            ruDay(loan.due_at),
            status(loan),
            returnButton(loan),
          ]),
        ),
    });
  } catch (error) {
    renderPanel(list, { error: toUserMessage(error), onRetry: loadLoans });
  }
}

async function loadBooks() {
  const select = form.elements.book_id;
  const { items } = await getBooks({ available_only: true, size: 100 });
  select.replaceChildren(
    el('option', 'Выберите книгу', { value: '' }),
    ...items.map((book) => el('option', `${book.title} — ${book.author_name} (${book.available_copies})`, { value: book.id })),
  );
  if (wanted && items.some((book) => String(book.id) === wanted)) select.value = wanted;
}

async function refresh() {
  await Promise.all([loadLoans(), loadBooks().catch((error) => showMessage(message, toUserMessage(error)))]);
}

if (user) {
  renderNav();
  if (isStaff(user)) document.querySelector('#loans-title').textContent = 'Все выдачи';
  form.elements.due_at.value = isoDay(14);
  form.elements.due_at.min = isoDay(1);
  form.elements.due_at.max = isoDay(30);
  onSubmit(
    form,
    ({ book_id: book, due_at: due }) => (!book ? 'Выберите книгу' : !due ? 'Укажите срок возврата' : ''),
    async ({ book_id: book, due_at: due }) => {
      await createLoan({ book_id: Number(book), due_at: due });
      await refresh();
    },
    toUserMessage,
  );
  refresh();
}
