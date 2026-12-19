// Чистые функции: не трогают DOM, сеть и не меняют переданные аргументы.

export const GENRE_NAMES = {
  novel: 'Новелла',
  romance: 'Романтика',
  fantasy: 'Фэнтези',
  detective: 'Детектив',
  scifi: 'Фантастика',
};
export const GENRES = ['', ...Object.keys(GENRE_NAMES)]; // '' = «Все жанры»

// Значения совпадают с параметром sort собственного API
export const SORTS = ['title', '-year', 'year'];

export const DEFAULT_FILTERS = Object.freeze({
  query: '',
  genre: '',
  sort: 'title',
  onlyAvailable: false,
});

export const PAGE_SIZE = 12;
export const MIN_QUERY_LENGTH = 2;

// Один символ — слишком мало для поиска; пустая строка допустима (покажем весь каталог)
export function isQueryTooShort(query) {
  const length = query.trim().length;
  return length > 0 && length < MIN_QUERY_LENGTH;
}

export function buildSearchParams({ query, genre, sort, onlyAvailable }, page) {
  return { q: query.trim(), genre, sort, available_only: onlyAvailable, page, size: PAGE_SIZE };
}

export function totalPages(total) {
  return Math.max(1, Math.ceil(total / PAGE_SIZE));
}

// Из состояния получаем ровно одно из четырёх: loading | error | empty | success
export function getViewState({ loading, error, items }) {
  if (loading) return 'loading';
  if (error) return 'error';
  if (items.length === 0) return 'empty';
  return 'success';
}

// Список желаемого хранит «снимки» книг: id, название, автор.
// Так он отображается без запроса к API и не зависит от текущей выдачи.
export function isWished(wishlist, id) {
  return wishlist.some((item) => item.id === id);
}

export function toggleWish(wishlist, book) {
  if (isWished(wishlist, book.id)) return wishlist.filter((item) => item.id !== book.id);
  return [...wishlist, { id: book.id, title: book.title, author: book.author_name }];
}
