// Код ошибки API -> текст для пользователя. Чистая функция, DOM не трогает.
const FIELD_NAMES = {
  title: 'Название',
  isbn: 'ISBN',
  author_id: 'Автор',
  genres: 'Жанр',
  year: 'Год',
  total_copies: 'Число экземпляров',
  email: 'E-mail',
  password: 'Пароль',
  full_name: 'Имя',
  book_id: 'Книга',
  due_at: 'Вернуть до',
};

const MESSAGES = {
  not_found: 'Запись не найдена. Возможно, её удалили.',
  forbidden: 'У вас нет прав на это действие.',
  unauthorized: 'Сессия истекла. Войдите снова.',
  service_unavailable: 'Сервис временно недоступен. Попробуйте позже.',
};

// Здесь сервер объясняет причину точнее, чем общий текст: «Свободных экземпляров нет»
const USE_SERVER_TEXT = new Set(['conflict', 'too_many_attempts']);

export function toUserMessage(error) {
  if (error?.kind === 'network') return 'Нет соединения с сервером. Проверьте сеть и попробуйте ещё раз.';
  if (error?.kind === 'parse') return 'Сервер вернул непонятный ответ. Попробуйте ещё раз.';
  if (USE_SERVER_TEXT.has(error?.code)) return error.message;
  if (error?.code === 'validation_error') {
    const fields = (error.details?.fields ?? []).map((f) => `${FIELD_NAMES[f.field] ?? f.field}: ${f.message}`);
    return fields.join('; ') || error.message;
  }
  if (MESSAGES[error?.code]) return MESSAGES[error.code];
  if (error?.requestId) return `Не удалось выполнить действие. Код обращения: ${error.requestId}`;
  if (error?.kind === 'server') return 'Сервер недоступен. Попробуйте позже.';
  return 'Не удалось выполнить действие. Попробуйте позже.';
}

// На форме входа код 401 значит «неверный пароль», а не «сессия истекла»
export const toLoginMessage = (error) => (error?.status === 401 ? error.message : toUserMessage(error));
