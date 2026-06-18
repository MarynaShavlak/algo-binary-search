"""Реалізації двійкового (бінарного) пошуку (Binary Search).

Модуль містить кілька рівнів реалізації — від базової «з конспекту» до
навчально-інструментованої:

* :func:`binary_search` — базова реалізація з конспекту: тримаємо діапазон
  ``[low, high]``, дивимось на його **середину** ``mid`` і відкидаємо половину —
  ліву (``low = mid + 1``), якщо ``arr[mid] < x``, або праву (``high = mid - 1``),
  якщо ``arr[mid] > x``; на ``arr[mid] == x`` повертаємо ``mid``. Саме її код
  розібрано в README рядок за рядком.
* :func:`binary_search_recursive` — той самий алгоритм, але **рекурсією** на
  піддіапазоні (наочний «розділяй і володарюй»; результат збігається дослівно).
* :func:`lower_bound` / :func:`upper_bound` — пошук **меж** у дусі модуля
  ``bisect``: перший індекс зі значенням ``>= x`` та перший зі значенням ``> x``.
  При дублікатах базовий :func:`binary_search` повертає **якийсь** індекс збігу, а
  межі дають перше/останнє входження й місце для вставки ``x``.
* :func:`binary_search_steps` — інструментована версія для покрокового розбору.
  Повторює логіку базової реалізації **дія в дію**, але кладе у **журнал подій**
  знімок діапазону ``[low, high]`` та проби ``mid`` після кожного порівняння
  разом із лічильником кроків. Саме її використовують візуалізації.

Допоміжні утиліти: :func:`count_steps` (кількість кроків без журналу) та
:func:`is_sorted` (перевірка **передумови**: масив мусить бути відсортований —
інакше двійковий пошук некоректний).

Двійковий пошук **не змінює** масив, але вимагає, щоб той був **відсортований**:
це головна ціна методу й прямий зв'язок із сортуваннями (саме вони уможливлюють
такий швидкий пошук). Метрика «ціни» тут — **кількість кроків** (порівнянь
``arr[mid]`` з ``x``), а це :math:`O(\\log n)`: подвоєння ``n`` додає лише один
крок. Цей модуль НЕ залежить від ``matplotlib`` — ``import binary_search``
лишається легким.
"""

from __future__ import annotations

from typing import Callable, Dict, Hashable, List, Optional, Sequence

#: Один запис журналу подій :func:`binary_search_steps` (див. докстрінг функції).
Event = Dict[str, object]


def binary_search(arr, x):
    """Базова реалізація двійкового пошуку (код з конспекту).

    Код навмисно збережено у вигляді «з конспекту» — саме він розібраний у
    README рядок за рядком. Тримає діапазон ``[low, high]``; на кожному кроці
    обчислює середину ``mid`` і порівнює ``arr[mid]`` із ``x``: якщо менше —
    відкидає ліву половину (``low = mid + 1``), якщо більше — праву
    (``high = mid - 1``), якщо рівне — повертає ``mid``. Коли ``low > high``,
    діапазон порожній і елемента немає — повертає ``-1``.

    **Передумова:** ``arr`` має бути **відсортований** за зростанням, інакше
    результат не визначений. ``arr`` не змінюється. Складність:
    :math:`O(\\log n)` порівнянь, :math:`O(1)` додаткової пам'яті.
    """
    low = 0
    high = len(arr) - 1
    mid = 0

    while low <= high:

        mid = (high + low) // 2

        # якщо x більше за значення посередині списку, ігноруємо ліву половину
        if arr[mid] < x:
            low = mid + 1

        # якщо x менше за значення посередині списку, ігноруємо праву половину
        elif arr[mid] > x:
            high = mid - 1

        # інакше x присутній на позиції і повертаємо його
        else:
            return mid

    # якщо елемент не знайдений
    return -1


def binary_search_recursive(arr, x, low: int = 0, high: Optional[int] = None) -> int:
    """Рекурсивний двійковий пошук — та сама логіка на піддіапазоні.

    Замість циклу ``while`` алгоритм рекурсивно викликає себе на лівій або правій
    половині поточного діапазону ``[low, high]``. Це наочний приклад стратегії
    **«розділяй і володарюй»** (як у швидкому сортуванні чи сортуванні злиттям):
    задача щоразу зводиться до вдвічі меншої. Результат **дослівно** збігається з
    ітеративним :func:`binary_search`.

    Базові випадки рекурсії: ``low > high`` — діапазон порожній, повертаємо
    ``-1``; ``arr[mid] == x`` — знайдено, повертаємо ``mid``.
    """
    if high is None:
        high = len(arr) - 1
    if low > high:                      # порожній діапазон → елемента немає
        return -1
    mid = (high + low) // 2
    if arr[mid] < x:                    # шукане праворуч → ліву половину відкидаємо
        return binary_search_recursive(arr, x, mid + 1, high)
    elif arr[mid] > x:                  # шукане ліворуч → праву половину відкидаємо
        return binary_search_recursive(arr, x, low, mid - 1)
    else:                              # arr[mid] == x → знайдено
        return mid


def lower_bound(arr, x) -> int:
    """Перший індекс ``i``, для якого ``arr[i] >= x`` (як ``bisect.bisect_left``).

    На відсортованому масиві з дублікатами це **перше входження** ``x`` (якщо
    воно є) або позиція, **куди вставити** ``x``, щоб масив лишився
    відсортованим (якщо ``x`` немає). Базовий :func:`binary_search` при
    дублікатах повертає **якийсь** індекс збігу, не обов'язково перший — а
    :func:`lower_bound` завжди знаходить найлівіший.

    Повертає значення в діапазоні ``[0, len(arr)]``.
    """
    low, high = 0, len(arr)
    while low < high:
        mid = (low + high) // 2
        if arr[mid] < x:                # arr[mid] точно лівіше за межу → відкидаємо
            low = mid + 1
        else:                           # arr[mid] >= x → межа не правіше за mid
            high = mid
    return low


def upper_bound(arr, x) -> int:
    """Перший індекс ``i``, для якого ``arr[i] > x`` (як ``bisect.bisect_right``).

    На відсортованому масиві з дублікатами це індекс **відразу за останнім
    входженням** ``x``; разом із :func:`lower_bound` дає піврозкритий проміжок
    усіх входжень ``[lower_bound, upper_bound)``, а отже і їхню **кількість**
    (``upper_bound - lower_bound``).

    Повертає значення в діапазоні ``[0, len(arr)]``.
    """
    low, high = 0, len(arr)
    while low < high:
        mid = (low + high) // 2
        if arr[mid] <= x:               # arr[mid] <= x → межа правіше за mid
            low = mid + 1
        else:                           # arr[mid] > x → межа не правіше за mid
            high = mid
    return low


def binary_search_steps(arr: Sequence, x) -> "tuple[int, List[Event]]":
    """Інструментований двійковий пошук для покрокового розбору.

    Повторює :func:`binary_search` **дія в дію** — той самий порядок обчислень
    ``mid`` і порівнянь, — але після кожного порівняння кладе у журнал знімок
    стану. Масив **не змінюється**, рухаються лише межі ``low``/``high`` (вікно
    звужується вдвічі) та проба ``mid``.

    :returns: кортеж ``(result, events)``, де ``result`` — знайдений індекс або
        ``-1``, а ``events`` — журнал подій. Типи подій (поле ``kind``):

        * ``"init"`` — стартовий знімок (повний діапазон ``[0, n-1]``, нічого не
          перевірено);
        * ``"probe"`` — порівняння ``arr[mid]`` з ``x``, що **не дало** збігу:
          ``compare`` — ``"lt"`` (``arr[mid] < x``) або ``"gt"`` (``arr[mid] > x``),
          ``decision`` — ``"right"`` (відкидаємо ліву половину, ``low = mid + 1``)
          або ``"left"`` (відкидаємо праву, ``high = mid - 1``);
        * ``"found"`` — порівняння, що **дало** збіг (``arr[mid] == x``):
          ``decision == "found"``, повертаємо ``mid``;
        * ``"not_found"`` — діапазон спорожнів (``low > high``): результат ``-1``;
        * ``"final"`` — підсумок (``result`` і кількість кроків).

        Спільні поля будь-якої події: ``array`` (знімок масиву — незмінний),
        ``target`` (шукане ``x``), ``low``/``high`` (межі поточного діапазону —
        для ``probe``/``found`` це діапазон **на момент** обчислення ``mid``, ще
        до відкидання половини; для ``not_found`` — уже схрещені межі),
        ``mid`` (індекс проби або ``None``), ``value`` (``arr[mid]`` для
        порівнянь), ``compare``/``decision`` (як вище), ``steps`` (накопичена
        кількість кроків) і ``result`` (знайдений індекс / ``-1`` / ``None``,
        поки не вирішено).

        Кожне **порівняння** збільшує ``steps`` рівно на одиницю: невдале дає
        подію ``"probe"``, вдале — ``"found"``. Тож кількість кроків дорівнює
        числу подій ``"probe"`` плюс одиниця за ``"found"`` (якщо збіг був).
    """
    a = list(arr)
    low = 0
    high = len(a) - 1
    steps = 0

    def snapshot(kind: str, *, low: int, high: int, mid: Optional[int],
                 value: object = None, compare: Optional[str] = None,
                 decision: Optional[str] = None,
                 result: Optional[int] = None) -> Event:
        return {
            "kind": kind,
            "array": list(a),
            "target": x,
            "low": low,
            "high": high,
            "mid": mid,
            "value": value,
            "compare": compare,
            "decision": decision,
            "steps": steps,
            "result": result,
        }

    events: List[Event] = [snapshot("init", low=low, high=high, mid=None)]

    result = -1
    while low <= high:
        mid = (high + low) // 2
        value = a[mid]
        steps += 1
        if value < x:
            events.append(snapshot("probe", low=low, high=high, mid=mid,
                                    value=value, compare="lt", decision="right"))
            low = mid + 1
        elif value > x:
            events.append(snapshot("probe", low=low, high=high, mid=mid,
                                    value=value, compare="gt", decision="left"))
            high = mid - 1
        else:
            result = mid
            events.append(snapshot("found", low=low, high=high, mid=mid,
                                    value=value, compare="eq", decision="found",
                                    result=mid))
            break
    else:
        events.append(snapshot("not_found", low=low, high=high, mid=None, result=-1))

    events.append(snapshot("final", low=low, high=high,
                           mid=(result if result >= 0 else None), result=result))
    return result, events


def count_steps(arr: Sequence, x) -> int:
    """Кількість кроків (порівнянь ``arr[mid]`` з ``x``) до результату — без журналу.

    Зручно для таблиць «ціни» алгоритму. Рахує через :func:`binary_search_steps`,
    тож число гарантовано збігається з тим, що показано в покрокових кадрах.

    Найкращий випадок (``x`` одразу в першому ``mid``) — ``1``; гірший (елемент
    відсутній або «лист» дерева пошуку) — ``⌊log2 n⌋ + 1``.
    """
    _, events = binary_search_steps(arr, x)
    return int(events[-1]["steps"])


def is_sorted(
    arr: Sequence,
    *,
    key: Optional[Callable[[object], Hashable]] = None,
) -> bool:
    """Чи відсортований ``arr`` за зростанням (за ключем ``key``)?

    Це **передумова** коректності двійкового пошуку: на невідсортованих даних
    алгоритм може «відкинути» половину, у якій насправді лежить шукане значення,
    і повернути ``-1`` для наявного елемента. Тому перед пошуком має сенс
    перевірити масив цією утилітою (приклади й тести працюють лише з
    відсортованими інстансами).
    """
    keyf = key if key is not None else (lambda v: v)
    return all(keyf(arr[i]) <= keyf(arr[i + 1]) for i in range(len(arr) - 1))
