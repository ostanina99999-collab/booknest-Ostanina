import { request } from './client.js';

export const getBooks = (params, options) => request('/books', { params, ...options });
export const getBook = (id, options) => request(`/books/${id}`, options);
export const createBook = (body) => request('/books', { method: 'POST', body });
export const updateBook = (id, body) => request(`/books/${id}`, { method: 'PATCH', body });
export const deleteBook = (id) => request(`/books/${id}`, { method: 'DELETE' });
export const getAuthors = () => request('/authors', { params: { size: 100 } });

export const getLoans = (params) => request('/loans', { params });
export const createLoan = (body) => request('/loans', { method: 'POST', body });
export const returnLoan = (id) => request(`/loans/${id}`, { method: 'PATCH', body: { returned: true } });
