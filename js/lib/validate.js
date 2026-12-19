// Чистые проверки форм. Возвращают текст ошибки или пустую строку. Сервер всё равно проверяет данные сам.
const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

export function validateLogin({ email, password }) {
  if (!EMAIL.test(email.trim())) return 'Неверный формат e-mail';
  if (password === '') return 'Введите пароль';
  return '';
}

export function validateRegister({ full_name: name, email, password }) {
  if (name.trim().length < 2) return 'Укажите имя и фамилию';
  if (!EMAIL.test(email.trim())) return 'Неверный формат e-mail';
  if (password.length < 8 || !/\p{L}/u.test(password) || !/\d/.test(password)) {
    return 'Пароль: минимум 8 символов, буквы и цифры';
  }
  return '';
}

export function validateBook({ title, isbn, author_id: author, year, total_copies: copies }) {
  if (title.trim() === '') return 'Укажите название';
  if (!/^\d{13}$/.test(isbn.replace(/[\s-]/g, ''))) return 'ISBN должен состоять из 13 цифр';
  if (author === '') return 'Выберите автора';
  if (!(Number(year) >= 1450)) return 'Укажите год не раньше 1450';
  if (!(Number(copies) >= 1)) return 'Число экземпляров должно быть не меньше 1';
  return '';
}
