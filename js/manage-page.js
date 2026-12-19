import { createBook, deleteBook, getAuthors, getBooks, updateBook } from './api/library.js';
import { requireAuth } from './auth/guard.js';
import { GENRE_NAMES } from './lib/books.js';
import { apiMessage } from './lib/errors.js';
import { validateBook } from './lib/validate.js';
import { el, onSubmit, renderPanel, showMessage, table } from './ui/dom.js';
import { renderNav } from './ui/nav.js';

const user = requireAuth({ staff: true });
const form = document.querySelector('#book-form');
const list = document.querySelector('#books');
const message = document.querySelector('#books-message');
let editing = null; // книга, которую редактируем; null — создаём новую

function setEditing(book) {
  editing = book;
  document.querySelector('#form-title').textContent = book ? `Редактирование: ${book.title}` : 'Новая книга';
  if (!book) return;
  for (const name of ['title', 'isbn', 'author_id', 'year', 'total_copies']) form.elements[name].value = book[name];
  form.elements.genre.value = book.genres[0];
  form.scrollIntoView({ block: 'start' });
  form.elements.title.focus({ preventScroll: true });
}

function actions(book) {
  const box = el('span', undefined, { class: 'actions' });
  const edit = el('button', 'Изменить', { type: 'button', class: 'btn', 'aria-label': `Изменить «${book.title}»` });
  edit.addEventListener('click', () => setEditing(book));
  const remove = el('button', 'Удалить', { type: 'button', class: 'btn btn--ghost', 'aria-label': `Удалить «${book.title}»` });
  remove.addEventListener('click', async () => {
    remove.disabled = true;
    try {
      await deleteBook(book.id);
      showMessage(message, `Книга «${book.title}» удалена`);
      await loadBooks();
    } catch (error) {
      showMessage(message, `${book.title}: ${apiMessage(error)}`);
      remove.disabled = false;
    }
  });
  box.append(edit, remove);
  return box;
}

async function loadBooks() {
  renderPanel(list, { loading: true });
  try {
    const { items, total } = await getBooks({ size: 100 });
    renderPanel(list, {
      items,
      emptyText: 'В каталоге пока нет книг.',
      draw: () =>
        table(
          `Всего книг: ${total}`,
          ['Название', 'Автор', 'Жанры', 'Год', 'Свободно', ''],
          items.map((book) => [
            book.title,
            book.author_name,
            book.genres.map((code) => GENRE_NAMES[code]).join(', '),
            String(book.year),
            `${book.available_copies} из ${book.total_copies}`,
            actions(book),
          ]),
        ),
    });
  } catch (error) {
    renderPanel(list, { error: apiMessage(error), onRetry: loadBooks });
  }
}

async function loadAuthors() {
  const { items } = await getAuthors();
  form.elements.author_id.append(...items.map((author) => el('option', author.name, { value: author.id })));
}

function toPayload({ title, isbn, author_id: author, genre, year, total_copies: copies }) {
  // Форма показывает один жанр; если его не меняли, остальные жанры книги сохраняются
  const genres = editing && editing.genres[0] === genre ? editing.genres : [genre];
  return { title, isbn, author_id: Number(author), genres, year: Number(year), total_copies: Number(copies) };
}

if (user) {
  renderNav();
  form.addEventListener('reset', () => {
    setEditing(null);
    showMessage(form.querySelector('.form__error'), '');
  });
  onSubmit(
    form,
    validateBook,
    async (data) => {
      const saved = editing ? await updateBook(editing.id, toPayload(data)) : await createBook(toPayload(data));
      showMessage(message, `Книга «${saved.title}» сохранена`);
      form.reset();
      await loadBooks();
    },
    apiMessage,
  );
  loadAuthors().catch((error) => showMessage(message, apiMessage(error)));
  loadBooks();
}
