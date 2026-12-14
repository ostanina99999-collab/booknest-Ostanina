import { request, ApiError, COVERS_URL } from './client.js';
import { buildSearchParams, PAGE_SIZE } from '../lib/books.js';

export const NO_COVER = 'images/no-cover.svg';

export function coverUrl(coverId, size = 'M') {
  return coverId ? `${COVERS_URL}/b/id/${coverId}-${size}.jpg` : NO_COVER;
}

function isAbort(error) {
  return error instanceof Error && error.name === 'AbortError';
}

// Приводим документ API к виду, который понимает интерфейс
function mapDoc(doc) {
  return {
    id: String(doc.key).replace('/works/', ''),
    title: doc.title ?? 'Без названия',
    author: (doc.author_name ?? []).slice(0, 2).join(', ') || 'Автор не указан',
    year: doc.first_publish_year ?? null,
    rating: doc.ratings_average ? Math.round(doc.ratings_average * 10) / 10 : null,
    cover: coverUrl(doc.cover_i),
    hasEbook: Boolean(doc.ebook_access) && doc.ebook_access !== 'no_ebook',
  };
}

export async function searchBooks(filters, page, { signal } = {}) {
  const data = await request('/search.json', buildSearchParams(filters, page), { signal });
  return {
    items: (data.docs ?? []).map(mapDoc),
    total: data.numFound ?? 0,
    page,
    pageSize: PAGE_SIZE,
  };
}

// Необязательные запросы (автор, рейтинг): при сбое возвращаем null, но отмену пробрасываем
function optional(promise) {
  return promise.catch((error) => {
    if (isAbort(error)) throw error;
    return null;
  });
}

export async function getBook(id, { signal } = {}) {
  if (!/^OL\d+W$/.test(id)) {
    throw new ApiError('Некорректный идентификатор', { status: 404, kind: 'client' });
  }

  const work = await request(`/works/${id}.json`, {}, { signal });
  const authorKeys = (work.authors ?? []).map((item) => item.author?.key).filter(Boolean).slice(0, 3);

  // Независимые запросы идут параллельно
  const [authors, ratings] = await Promise.all([
    Promise.all(authorKeys.map((key) => optional(request(`${key}.json`, {}, { signal })))),
    optional(request(`/works/${id}/ratings.json`, {}, { signal })),
  ]);

  const description =
    typeof work.description === 'string' ? work.description : (work.description?.value ?? '');

  return {
    id,
    title: work.title ?? 'Без названия',
    authors: authors.filter(Boolean).map((author) => author.name),
    description: description.trim(),
    year: work.first_publish_date ?? null,
    subjects: (work.subjects ?? []).slice(0, 6),
    cover: coverUrl(work.covers?.[0], 'L'),
    rating: ratings?.summary?.average ? Math.round(ratings.summary.average * 10) / 10 : null,
    ratingsCount: ratings?.summary?.count ?? 0,
  };
}
