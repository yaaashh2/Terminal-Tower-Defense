"""A small reusable binary min-heap."""

from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class MinHeap(Generic[T]):
    """Min-heap for values that support ordering comparisons."""

    def __init__(self) -> None:
        self._items: List[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)
        index = len(self._items) - 1
        while index > 0:
            parent = (index - 1) // 2
            if not self._items[index] < self._items[parent]:
                break
            self._items[index], self._items[parent] = (
                self._items[parent],
                self._items[index],
            )
            index = parent

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty min-heap")
        minimum = self._items[0]
        last = self._items.pop()
        if self._items:
            self._items[0] = last
            index = 0
            while True:
                left = index * 2 + 1
                right = left + 1
                smallest = index
                if left < len(self._items) and self._items[left] < self._items[smallest]:
                    smallest = left
                if right < len(self._items) and self._items[right] < self._items[smallest]:
                    smallest = right
                if smallest == index:
                    break
                self._items[index], self._items[smallest] = (
                    self._items[smallest],
                    self._items[index],
                )
                index = smallest
        return minimum

    def peek(self) -> T:
        if not self._items:
            raise IndexError("peek from empty min-heap")
        return self._items[0]

    def size(self) -> int:
        return len(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __bool__(self) -> bool:
        return bool(self._items)
