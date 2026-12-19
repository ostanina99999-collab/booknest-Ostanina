import { GENRES, SORTS } from './lib/books.js';

// v3: книги берутся из собственного API, id стали числами (данные v2 из Open Library игнорируются)
const KEY = 'booknest:v3';

const isString = (value) => typeof value === 'string';
const isWishItem = (item) =>
  item !== null &&
  typeof item === 'object' &&
  Number.isInteger(item.id) &&
  isString(item.title) &&
  isString(item.author);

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
      onlyAvailable: typeof data.onlyAvailable === 'boolean' ? data.onlyAvailable : defaults.onlyAvailable,
    };
  } catch {
    return defaults;
  }
}

// Сохраняем только фильтры и список желаемого; страница и результаты API не сохраняются
export function save({ wishlist, query, genre, sort, onlyAvailable }) {
  try {
    localStorage.setItem(KEY, JSON.stringify({ wishlist, query, genre, sort, onlyAvailable }));
  } catch {
    // хранилище недоступно или переполнено — приложение работает без сохранения
  }
}
