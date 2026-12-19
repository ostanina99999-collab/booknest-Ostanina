import { DEFAULT_FILTERS, toggleWish, isQueryTooShort, totalPages } from './lib/books.js';
import { debounce } from './lib/debounce.js';
import { searchBooks } from './api/books.js';
import { loadSaved, save } from './storage.js';
import { render } from './ui/render.js';
import { renderNav } from './ui/nav.js';

renderNav();

const DEBOUNCE_MS = 350;
const defaults = { ...DEFAULT_FILTERS, wishlist: [] };

// state — то, что выбрал пользователь; view — то, что вернул сервер
let state = { ...loadSaved(defaults), page: 1 };
let view = { loading: false, error: null, items: [], total: 0, tooShort: false };
let controller = null; // AbortController текущего запроса

function draw() {
  render(state, view);
}

function setState(patch) {
  state = { ...state, ...patch };
  save(state);
  draw();
}

async function load() {
  controller?.abort(); // устаревший запрос отменяем
  controller = null;

  if (isQueryTooShort(state.query)) {
    view = { loading: false, error: null, items: [], total: 0, tooShort: true };
    draw();
    return;
  }

  const own = new AbortController();
  controller = own;
  view = { ...view, loading: true, error: null, tooShort: false };
  draw();

  try {
    const data = await searchBooks(state, state.page, { signal: own.signal });
    view = { ...view, items: data.items, total: data.total };
  } catch (error) {
    if (error.name === 'AbortError') return; // отмена — не ошибка для пользователя
    view = { ...view, items: [], total: 0, error };
  } finally {
    // Индикатор снимаем всегда, но только если нас не заменил более новый запрос
    if (controller === own) {
      view = { ...view, loading: false };
      draw();
    }
  }
}

const debouncedLoad = debounce(load, DEBOUNCE_MS);

const form = document.querySelector('#filters');

form.addEventListener('input', (event) => {
  const patch = {
    query: form.elements.q.value,
    genre: form.elements.genre.value,
    sort: form.elements.sort.value,
    onlyEbooks: form.elements.ebooks.checked,
    page: 1,
  };
  if (event.target.name === 'q') {
    // Текст вводится часто: запрос отправляем только после паузы
    state = { ...state, ...patch };
    save(state);
    debouncedLoad();
  } else {
    debouncedLoad.cancel();
    state = { ...state, ...patch };
    save(state);
    load();
  }
});

// Без этого страница перезагрузится при отправке формы (например, по Enter в поиске)
form.addEventListener('submit', (event) => {
  event.preventDefault();
});

function findBook(id) {
  return view.items.find((book) => book.id === id) ?? state.wishlist.find((book) => book.id === id);
}

function goToPage(page) {
  state = { ...state, page };
  load();
  document.querySelector('.results').scrollIntoView({ block: 'start' });
}

// Делегирование: один слушатель на <main> обслуживает все кнопки, даже созданные позже
document.querySelector('main').addEventListener('click', (event) => {
  const button = event.target.closest('[data-action]');
  if (button === null) return;

  switch (button.dataset.action) {
    case 'toggle-wish':
    case 'remove-wish': {
      const book = findBook(button.dataset.id);
      if (book) setState({ wishlist: toggleWish(state.wishlist, book) });
      break;
    }
    case 'reset':
      debouncedLoad.cancel();
      state = { ...state, ...DEFAULT_FILTERS, page: 1 };
      save(state);
      load();
      break;
    case 'retry':
      load();
      break;
    case 'prev':
      if (state.page > 1) goToPage(state.page - 1);
      break;
    case 'next':
      if (state.page < totalPages(view.total)) goToPage(state.page + 1);
      break;
    default:
      break;
  }
});

// Если файла обложки нет — подставляем заглушку.
// Событие error не всплывает, поэтому слушаем его на стадии перехвата (третий аргумент true).
const NO_COVER = 'images/no-cover.svg';
document.querySelector('main').addEventListener(
  'error',
  (event) => {
    const img = event.target;
    if (img.tagName !== 'IMG' || img.dataset.fallback === '1') return;
    img.dataset.fallback = '1';
    img.src = NO_COVER;
  },
  true,
);

load();
