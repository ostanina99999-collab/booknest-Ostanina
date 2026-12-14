"""Общая основа хранилищ в памяти: словарь id -> запись и генерация идентификаторов."""


class MemoryStore[T]:
    def __init__(self) -> None:
        self._items: dict[int, T] = {}
        self._next_id = 1

    def _allocate_id(self) -> int:
        new_id = self._next_id
        self._next_id += 1
        return new_id

    def get(self, item_id: int) -> T | None:
        return self._items.get(item_id)

    def delete(self, item_id: int) -> bool:
        return self._items.pop(item_id, None) is not None

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1
