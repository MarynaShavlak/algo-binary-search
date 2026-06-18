"""Навчальна реалізація та візуалізація двійкового (бінарного) пошуку (Binary Search).

Пакет розділено на модулі:

* :mod:`binary_search.core` — сам алгоритм (``binary_search``,
  ``binary_search_recursive``, ``lower_bound``/``upper_bound``,
  ``binary_search_steps``), лічильник кроків та утиліти (``count_steps``,
  ``is_sorted``);
* :mod:`binary_search.visualization` — функції малювання вікна ``[low..high]``,
  кроків, еволюції, пояснення логарифма та графіка «лінійний проти двійкового»
  (потребують ``matplotlib``);
* :mod:`binary_search.walkthrough` — покрокова візуалізація «код ↔ масив» із
  підсвічуванням активних рядків коду (потребує ``matplotlib``);
* :mod:`binary_search.animation` — збірка анімацій GIF (Pillow) + MP4 (ffmpeg).

``core`` та ``i18n`` не тягнуть ``matplotlib``, тож ``import binary_search``
лишається легким; модулі малювання імпортують явно
(``from binary_search.visualization import …`` / ``… .walkthrough import …``).

Приклад::

    from binary_search import binary_search, lower_bound, upper_bound

    arr = [1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]
    print(binary_search(arr, 15))     # 6
    print(binary_search([1, 2, 2, 2, 3], 2))  # якийсь індекс збігу (тут 2)
    print(lower_bound([1, 2, 2, 2, 3], 2))    # 1 (перше входження)
    print(upper_bound([1, 2, 2, 2, 3], 2))    # 4 (за останнім входженням)
"""

from .core import (
    Event,
    binary_search,
    binary_search_recursive,
    binary_search_steps,
    count_steps,
    is_sorted,
    lower_bound,
    upper_bound,
)
from .i18n import get_lang, set_lang, t

__all__ = [
    "binary_search",
    "binary_search_recursive",
    "lower_bound",
    "upper_bound",
    "binary_search_steps",
    "count_steps",
    "is_sorted",
    "Event",
    # двомовні підписи (uk/en) — без важких залежностей, тож безпечно тут
    "t",
    "set_lang",
    "get_lang",
]

# Єдине джерело правди для версії пакета: pyproject.toml читає його звідси через
# [tool.setuptools.dynamic] version = { attr = "binary_search.__version__" }.
__version__ = "1.0.0"
