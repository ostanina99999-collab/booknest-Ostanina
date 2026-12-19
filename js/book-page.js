import { getBook } from './api/library.js';
import { toUserMessage } from './lib/errors.js';
import { isWished, toggleWish, DEFAULT_FILTERS } from './lib/books.js';
import { loadSaved, save } from './storage.js';
import { el } from './ui/dom.js';
import { renderNav } from './ui/nav.js';
import { createCover, genreText } from './ui/render.js';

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
  document.title = `BookNest — ${book.title}`;
  document.querySelector('#book-title').textContent = book.title;
  document.querySelector('#crumb').textContent = book.title;
  document.querySelector('#book-cover').replaceChildren(createCover(book));

  const facts = document.querySelector('#book-facts');
  facts.replaceChildren();
  addFact(facts, 'Автор', book.author_name);
  addFact(facts, 'Год первой публикации', book.year);
  addFact(facts, 'Жанры', genreText(book));
  addFact(facts, 'ISBN', book.isbn);
  addFact(facts, 'Свободно', `${book.available_copies} из ${book.total_copies}`);

  document.querySelector('#book-description').textContent =
    book.description || 'Описание для этой книги пока не добавлено.';

  const take = document.querySelector('#book-take');
  take.hidden = book.available_copies === 0;
  take.href = `loan.html?book=${book.id}`;

  document.querySelector('#book-wish').onclick = () => {
    const saved = loadSaved(defaults);
    save({ ...saved, wishlist: toggleWish(saved.wishlist, book) });
    renderWishButton(book);
  };
  renderWishButton(book);
}

async function load() {
  show('loading');
  try {
    const book = await getBook(encodeURIComponent(id));
    renderBook(book);
    show('success');
  } catch (error) {
    document.querySelector('#book-title').textContent = 'Книга не загружена';
    document.querySelector('#book-error-message').textContent = toUserMessage(error);
    // Для 404 повтор бессмысленен — прячем кнопку
    document.querySelector('#book-retry').hidden = error.status === 404 || error.status === 422;
    show('error');
  } finally {
    // Индикатор загрузки снимаем в любом случае
    if (panels.loading) panels.loading.hidden = true;
  }
}

document.querySelector('#book-retry').addEventListener('click', load);

load();
