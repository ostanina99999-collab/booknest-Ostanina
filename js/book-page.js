import { getBook } from './api/books.js';
import { errorMessage } from './lib/errors.js';
import { isWished, toggleWish, DEFAULT_FILTERS } from './lib/books.js';
import { loadSaved, save } from './storage.js';
import { el } from './ui/dom.js';
import { renderNav } from './ui/nav.js';

renderNav();

const id = new URLSearchParams(location.search).get('id') ?? '';
const defaults = { ...DEFAULT_FILTERS, wishlist: [] };

const panels = {
  loading: document.querySelector('#book-loading'),
  error: document.querySelector('#book-error'),
  success: document.querySelector('#book-content'),
};

// На экране всегда ровно одно из трёх: загрузка, ошибка или книга
function show(name) {
  for (const [key, node] of Object.entries(panels)) node.hidden = key !== name;
}

function addFact(list, term, value) {
  if (!value) return;
  list.append(el('dt', term), el('dd', value));
}

function renderWishButton(book) {
  const saved = loadSaved(defaults);
  const wished = isWished(saved.wishlist, book.id);
  const button = document.querySelector('#book-wish');
  button.textContent = wished ? 'В моём списке' : 'Хочу прочитать';
  button.setAttribute('aria-pressed', String(wished));
}

function renderBook(book) {
  const author = book.authors.join(', ') || 'Автор не указан';
  document.title = `BookNest — ${book.title}`;
  document.querySelector('#book-title').textContent = book.title;
  document.querySelector('#crumb').textContent = book.title;

  const cover = document.querySelector('#book-cover');
  cover.src = book.cover;
  cover.alt = `Обложка книги «${book.title}»`;

  const facts = document.querySelector('#book-facts');
  facts.replaceChildren();
  addFact(facts, 'Автор', author);
  addFact(facts, 'Год первой публикации', book.year);
  addFact(
    facts,
    'Рейтинг',
    book.rating ? `${book.rating} (оценок: ${book.ratingsCount})` : null,
  );
  addFact(facts, 'Темы', book.subjects.join(', '));

  document.querySelector('#book-description').textContent =
    book.description || 'Описание для этой книги пока не добавлено.';

  const button = document.querySelector('#book-wish');
  button.onclick = () => {
    const saved = loadSaved(defaults);
    const snapshot = { id: book.id, title: book.title, author, cover: book.cover };
    save({ ...saved, wishlist: toggleWish(saved.wishlist, snapshot) });
    renderWishButton(book);
  };
  renderWishButton(book);
}

async function load() {
  show('loading');
  try {
    const book = await getBook(id);
    renderBook(book);
    show('success');
  } catch (error) {
    document.querySelector('#book-title').textContent = 'Книга не загружена';
    document.querySelector('#book-error-message').textContent = errorMessage(error);
    // Для 404 повтор бессмысленен — прячем кнопку
    document.querySelector('#book-retry').hidden = error.status === 404;
    show('error');
  } finally {
    // Индикатор загрузки снимаем в любом случае
    if (panels.loading) panels.loading.hidden = true;
  }
}

document.querySelector('#book-retry').addEventListener('click', load);

// Если файла обложки нет — подставляем заглушку
document.querySelector('#book-cover').addEventListener('error', (event) => {
  const img = event.target;
  if (img.dataset.fallback === '1') return;
  img.dataset.fallback = '1';
  img.src = 'images/no-cover.svg';
});

load();
