import { api } from './backend.js';

export const getBooks = (params, options) => api('/books', { params, ...options });
export const getBook = (id, options) => api(`/books/${id}`, options);
export const createBook = (body) => api('/books', { method: 'POST', body });
export const updateBook = (id, body) => api(`/books/${id}`, { method: 'PATCH', body });
export const deleteBook = (id) => api(`/books/${id}`, { method: 'DELETE' });
export const getAuthors = () => api('/authors', { params: { size: 100 } });

export const getLoans = (params) => api('/loans', { params });
export const createLoan = (body) => api('/loans', { method: 'POST', body });
export const returnLoan = (id) => api(`/loans/${id}`, { method: 'PATCH', body: { returned: true } });
