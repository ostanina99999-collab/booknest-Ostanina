// Чистые функции: не трогают DOM, сеть и не меняют переданные аргументы.

export const GENRE_NAMES = {
  novel: 'Новелла',
  romance: 'Романтика',
  fantasy: 'Фэнтези',
  detective: 'Детектив',
  scifi: 'Фантастика',
};
export const GENRES = ['', ...Object.keys(GENRE_NAMES)]; // '' = «Все жанры»

// Жанр интерфейса -> тема (subject) в Open Library
const GENRE_SUBJECTS = {
  novel: 'novel',
  romance: 'romance',
  fantasy: 'fantasy',
  detective: 'detective',
  scifi: 'science fiction',
};

// Значения сортировки совпадают с параметром sort API ('' = по релевантности)
export const SORTS = ['relevance', 'new', 'rating'];

export const DEFAULT_FILTERS = Object.freeze({
  query: '',
  genre: '',
  sort: 'relevance',
  onlyEbooks: false,
});

export const PAGE_SIZE = 20;
export const MAX_PAGES = 50;
export const MIN_QUERY_LENGTH = 2;
const DEFAULT_TERM = 'subject:fiction'; // что показываем, пока пользователь ничего не ввёл
const SEARCH_FIELDS = 'key,title,author_name,first_publish_year,cover_i,ratings_average,ebook_access';

// Один символ — слишком мало для поиска; пустая строка допустима (покажем подборку)
export function isQueryTooShort(query) {
  const length = query.trim().length;
  return length > 0 && length < MIN_QUERY_LENGTH;
}

export function buildQueryString({ query, genre, onlyEbooks }) {
  // Убираем символы, которые поисковый движок считает служебными
  const text = query.replace(/["\\:()]/g, ' ').replace(/\s+/g, ' ').trim();
  const parts = [];
  if (text !== '') parts.push(text);
  if (GENRE_SUBJECTS[genre]) parts.push(`subject:"${GENRE_SUBJECTS[genre]}"`);
  if (parts.length === 0) parts.push(DEFAULT_TERM);
  if (onlyEbooks) parts.push('has_fulltext:true');
  return parts.join(' ');
}

export function buildSearchParams(filters, page) {
  return {
    q: buildQueryString(filters),
    sort: filters.sort === 'relevance' ? '' : filters.sort,
    page,
    limit: PAGE_SIZE,
    fields: SEARCH_FIELDS,
  };
}

export function totalPages(total) {
  return Math.min(MAX_PAGES, Math.max(1, Math.ceil(total / PAGE_SIZE)));
}

// Из состояния получаем ровно одно из четырёх: loading | error | empty | success
export function getViewState({ loading, error, items }) {
  if (loading) return 'loading';
  if (error) return 'error';
  if (items.length === 0) return 'empty';
  return 'success';
}

// Список желаемого хранит «снимки» книг: id, название, автор, обложка.
// Так он отображается без запроса к API и не зависит от текущей выдачи.
export function isWished(wishlist, id) {
  return wishlist.some((item) => item.id === id);
}

export function toggleWish(wishlist, book) {
  if (isWished(wishlist, book.id)) return wishlist.filter((item) => item.id !== book.id);
  return [...wishlist, { id: book.id, title: book.title, author: book.author, cover: book.cover }];
}
