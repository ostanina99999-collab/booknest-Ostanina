import { isWished, getViewState, totalPages } from '../lib/books.js';
import { errorMessage } from '../lib/errors.js';

// Создаёт элемент. Текст всегда через textContent, поэтому innerHTML не нужен.
export function el(tag, text, attrs = {}) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  return node;
}

function createCard(book, wished) {
  const item = el('li');
  const card = el('article', undefined, { class: 'card' });

  const figure = el('figure');
  figure.append(
    el('img', undefined, {
      src: book.cover,
      alt: `Обложка книги «${book.title}»`,
      width: '300',
      height: '450',
      loading: 'lazy',
    }),
  );

  const title = el('h3');
  title.append(el('a', book.title, { href: `book.html?id=${encodeURIComponent(book.id)}` }));

  const meta = el('p', `${book.author}`);
  if (book.year) {
    meta.append(' · ', el('time', String(book.year), { datetime: String(book.year) }));
  }
  if (book.rating) meta.append(` · рейтинг ${book.rating}`);

  card.append(figure, title, meta);
  if (book.hasEbook) card.append(el('p', 'Есть электронная версия'));

  card.append(
    el('button', wished ? 'В моём списке' : 'Хочу прочитать', {
      type: 'button',
      class: 'btn',
      'data-action': 'toggle-wish',
      'data-id': book.id,
      'aria-pressed': String(wished),
    }),
  );

  item.append(card);
  return item;
}

function syncForm(state) {
  const form = document.querySelector('#filters');
  // Пишем в поле только если значение изменилось, чтобы не сбивать курсор при вводе
  if (form.elements.q.value !== state.query) form.elements.q.value = state.query;
  if (form.elements.genre.value !== state.genre) form.elements.genre.value = state.genre;
  if (form.elements.sort.value !== state.sort) form.elements.sort.value = state.sort;
  form.elements.ebooks.checked = state.onlyEbooks;
}

// Единое место, где переключаются состояния: на экране всегда ровно одно
const PANELS = {
  loading: '#state-loading',
  error: '#state-error',
  empty: '#state-empty',
  success: '#state-success',
};

function showPanel(name) {
  for (const [key, selector] of Object.entries(PANELS)) {
    document.querySelector(selector).hidden = key !== name;
  }
}

const TITLES = { loading: 'Загрузка…', error: 'Ошибка загрузки', empty: 'Ничего не найдено' };

function renderState(name, view) {
  showPanel(name);
  document.querySelector('.results').setAttribute('aria-busy', String(name === 'loading'));
  document.querySelector('#results-title').textContent =
    name === 'success' ? `Найдено книг: ${view.total}` : TITLES[name];

  if (name === 'error') {
    document.querySelector('#error-message').textContent = errorMessage(view.error);
  }
  if (name === 'empty') {
    document.querySelector('#empty-message').textContent = view.tooShort
      ? 'Введите в поиск минимум 2 символа.'
      : 'Ничего не найдено. Измените запрос или сбросьте фильтры.';
  }
}

function renderCatalog(view, wishlist) {
  document
    .querySelector('#catalog')
    .replaceChildren(...view.items.map((book) => createCard(book, isWished(wishlist, book.id))));
}

function renderPager(page, total) {
  const pages = totalPages(total);
  document.querySelector('#page-info').textContent = `Страница ${page} из ${pages}`;
  document.querySelector('[data-action="prev"]').disabled = page <= 1;
  document.querySelector('[data-action="next"]').disabled = page >= pages;
}

function renderWishlist(wishlist) {
  const list = document.querySelector('#wishlist-list');
  const items = wishlist.map((book) => {
    const li = el('li');
    li.append(
      el('span', `${book.title} — ${book.author} `),
      el('button', 'Удалить', {
        type: 'button',
        class: 'btn',
        'data-action': 'remove-wish',
        'data-id': book.id,
      }),
    );
    return li;
  });
  list.replaceChildren(...items);
  document.querySelector('#wishlist-empty').hidden = wishlist.length !== 0;
  document.querySelector('#wish-count').textContent = String(wishlist.length);
}

// Единственная функция, которая меняет страницу. Интерфейс = функция от state и view.
export function render(state, view) {
  syncForm(state);
  const name = getViewState(view);
  renderState(name, view);
  if (name === 'success') {
    renderCatalog(view, state.wishlist);
    renderPager(state.page, view.total);
  }
  renderWishlist(state.wishlist);
}
