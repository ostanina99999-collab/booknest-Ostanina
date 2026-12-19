// Создаёт элемент. Текст всегда через textContent, поэтому innerHTML не нужен.
export function el(tag, text, attrs = {}) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  return node;
}

// Показывает в контейнере ровно одно из четырёх состояний: загрузка, ошибка, пусто, данные
export function renderPanel(container, { loading, error, items, emptyText, onRetry, draw }) {
  if (loading) {
    container.replaceChildren(el('p', 'Загрузка…', { class: 'state state--loading', role: 'status' }));
    return;
  }
  if (error) {
    const box = el('div', undefined, { class: 'state state--error', role: 'alert' });
    const button = el('button', 'Повторить', { type: 'button', class: 'btn' });
    button.addEventListener('click', onRetry);
    box.append(el('p', error), button);
    container.replaceChildren(box);
    return;
  }
  container.replaceChildren(items.length === 0 ? el('p', emptyText, { class: 'state' }) : draw(items));
}

export function table(caption, headers, rows) {
  const node = el('table');
  const head = el('tr');
  head.append(...headers.map((text) => el('th', text, { scope: 'col' })));
  const thead = el('thead');
  thead.append(head);
  const tbody = el('tbody');
  for (const cells of rows) {
    const tr = el('tr');
    for (const cell of cells) {
      const td = el('td');
      td.append(cell);
      tr.append(td);
    }
    tbody.append(tr);
  }
  node.append(el('caption', caption), thead, tbody);
  const wrap = el('div', undefined, { class: 'table-wrap' });
  wrap.append(node);
  return wrap;
}

export function showMessage(node, text) {
  node.textContent = text;
  node.hidden = text === '';
}

// Отправка формы: кнопка заблокирована, пока идёт запрос; ошибка показывается под полями
export function onSubmit(form, validate, send, messageOf) {
  const output = form.querySelector('.form__error');
  const button = form.querySelector('[type="submit"]');
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    const problem = validate(data);
    showMessage(output, problem);
    if (problem) return;
    button.disabled = true;
    try {
      await send(data);
    } catch (error) {
      showMessage(output, messageOf(error));
    } finally {
      button.disabled = false;
    }
  });
}
