"""Дані прикладів — єдине джерело правди для всіх навчальних інстансів пошуку.

Навчальний інстанс двійкового пошуку — це **пара** (відсортований масив,
шукане значення): :class:`SearchCase`. Конструктор **перевіряє передумову** —
масив мусить бути відсортований (інакше двійковий пошук некоректний), тож
зіпсовані дані впадуть одразу на завантаженні модуля. Приклади лише імпортують
потрібний інстанс, тож дані визначені рівно один раз.

* :data:`INTRO` — основний інстанс із конспекту: масив ``[1, 3, 5, 8, 10, 12,
  15, 18, 20, 22, 24]``, шукаємо ``15`` → індекс ``6`` за **3 кроки** (саме цей
  покроковий розбір у конспекті);
* :data:`CONSPECT` — базовий приклад-драйвер із конспекту: ``[2, 3, 4, 10, 40]``,
  шукаємо ``10`` → індекс ``3`` (його програмний вивід «Element is present at
  index 3» відтворено дослівно);
* :data:`FOUR_STEPS` — той самий основний масив, але шукаємо ``18`` → індекс
  ``7`` за **4 кроки** (підказка конспекту «якби шукали 18, кроків було б 4»);
* :data:`BEST` — найкращий випадок: шукане одразу дорівнює першому ``mid`` →
  **1 крок**, :math:`O(1)`;
* :data:`ABSENT` — гірший випадок: елемента немає, повний спуск ``log n`` до
  ``-1`` (порожній діапазон ``low > high``);
* :data:`DUPLICATES` — масив із дублікатами ``[1, 2, 2, 2, 3, 4]``, шукаємо
  ``2``: базовий ``binary_search`` повертає **якийсь** індекс збігу, а межі
  ``lower_bound``/``upper_bound`` — перше/останнє входження.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Callable, List, Optional

# корінь репозиторію в sys.path (на випадок імпорту до _common)
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from binary_search.core import is_sorted  # noqa: E402


@dataclass(frozen=True)
class SearchCase:
    """Один навчальний інстанс: **відсортований** масив + шукане значення.

    :param array: відсортований за зростанням список (передумова перевіряється).
    :param target: шукане значення ``x``.
    :param name: коротка назва (для імен файлів/журналів).
    :param note: людський підпис випадку (для заголовків рисунків).
    :param label: функція підпису елемента; ``None`` — значення без зайвих нулів.
    """

    array: List = field(default_factory=list)
    target: object = None
    name: str = ""
    note: str = ""
    label: Optional[Callable[[object], str]] = None

    def __post_init__(self) -> None:
        # ПЕРЕДУМОВА двійкового пошуку: масив має бути відсортований.
        assert is_sorted(self.array), (
            f"SearchCase '{self.name}': масив не відсортований — {self.array}")

    @property
    def n(self) -> int:
        """Кількість елементів."""
        return len(self.array)

    def fresh(self) -> List:
        """Свіжа копія масиву (на випадок, якщо споживач його змінює)."""
        return list(self.array)


#: Основний масив із конспекту (11 елементів).
_MAIN = [1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]

#: Основний інстанс: шукаємо 15 → індекс 6 за 3 кроки (покроковий розбір конспекту).
INTRO = SearchCase(array=list(_MAIN), target=15, name="intro",
                   note="основний випадок (з конспекту)")

#: Приклад-драйвер із конспекту: шукаємо 10 у [2, 3, 4, 10, 40] → індекс 3.
CONSPECT = SearchCase(array=[2, 3, 4, 10, 40], target=10, name="conspect",
                      note="приклад-драйвер із конспекту")

#: Той самий масив, шукаємо 18 → індекс 7 за 4 кроки (підказка конспекту).
FOUR_STEPS = SearchCase(array=list(_MAIN), target=18, name="four_steps",
                        note="4 кроки: шукаємо 18 → індекс 7")

#: Найкращий випадок: 12 — це перший обчислений mid → 1 крок, O(1).
BEST = SearchCase(array=list(_MAIN), target=12, name="best",
                  note="найкращий випадок: target = перший mid → 1 крок")

#: Гірший випадок: 11 відсутній → повний спуск log n до -1 (порожній діапазон).
ABSENT = SearchCase(array=list(_MAIN), target=11, name="absent",
                    note="відсутній елемент: повний спуск до -1")

#: Дублікати: шукаємо 2 → binary_search дає якийсь індекс збігу; межі — перше/останнє.
DUPLICATES = SearchCase(array=[1, 2, 2, 2, 3, 4], target=2, name="duplicates",
                        note="дублікати: межі lower_bound / upper_bound")
