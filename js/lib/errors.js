// Понятный текст для каждого типа сбоя. Чистая функция, DOM не трогает.
export function errorMessage(error) {
  if (error?.kind === 'network') {
    return 'Нет соединения с интернетом. Проверьте сеть и нажмите «Повторить».';
  }
  if (error?.kind === 'parse') {
    return 'Сервер вернул непонятный ответ. Попробуйте ещё раз.';
  }
  if (error?.status === 404) {
    return 'Ничего не найдено по этому адресу (ошибка 404).';
  }
  if (error?.status === 429) {
    return 'Слишком много запросов (ошибка 429). Подождите немного и повторите.';
  }
  if (error?.kind === 'server') {
    return `Сервер временно недоступен (ошибка ${error.status}). Попробуйте позже.`;
  }
  if (error?.kind === 'client') {
    return `Сервер отклонил запрос (ошибка ${error.status}). Измените запрос.`;
  }
  return 'Произошла неизвестная ошибка. Попробуйте ещё раз.';
}

// Сообщения собственного API уже написаны для пользователя: показываем их, остальное — по типу сбоя
export function apiMessage(error) {
  return error?.kind === 'client' && error.message ? error.message : errorMessage(error);
}
