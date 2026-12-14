import { GENRES, SORTS } from './lib/books.js';

// v2: список желаемого теперь хранит объекты, а не числовые id (старые данные v1 игнорируются)
const KEY = 'booknest:v2';

const isString = (value) => typeof value === 'string';
const isWishItem = (item) =>
  item !== null &&
  typeof item === 'object' &&
  isString(item.id) &&
  isString(item.title) &&
  isString(item.author) &&
  isString(item.cover);

export function loadSaved(defaults) {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw === null) return defaults;
    const data = JSON.parse(raw);
    return {
      wishlist: Array.isArray(data.wishlist) ? data.wishlist.filter(isWishItem) : defaults.wishlist,
      query: isString(data.query) ? data.query : defaults.query,
      genre: GENRES.includes(data.genre) ? data.genre : defaults.genre,
      sort: SORTS.includes(data.sort) ? data.sort : defaults.sort,
      onlyEbooks: typeof data.onlyEbooks === 'boolean' ? data.onlyEbooks : defaults.onlyEbooks,
    };
  } catch {
    return defaults;
  }
}

// Сохраняем только фильтры и список желаемого; страница и результаты API не сохраняются
export function save({ wishlist, query, genre, sort, onlyEbooks }) {
  try {
    localStorage.setItem(KEY, JSON.stringify({ wishlist, query, genre, sort, onlyEbooks }));
  } catch {
    // хранилище недоступно или переполнено — приложение работает без сохранения
  }
}
