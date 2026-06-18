"""Тести коректності двійкового пошуку.

Покривають те, про що йдеться в README:

* ``binary_search`` повертає правильний індекс (значення на ньому дорівнює ``x``,
  а масив відсортований) або ``-1``, коли елемента немає — на всіх навчальних
  інстансах і на серії випадкових **відсортованих** масивів;
* **рекурсивний** варіант дає той самий результат, що й ітеративний;
* межі ``lower_bound`` / ``upper_bound`` правильні на дублікатах (звірка з
  ``bisect.bisect_left`` / ``bisect.bisect_right``);
* кількість кроків ``≤ ⌊log2 n⌋ + 1``;
* результати збігаються з лінійним скануванням (``x in arr`` / ``index``) на тих
  самих **відсортованих** даних;
* **передумова**: на невідсортованому вході поведінка не гарантована — тести
  працюють лише з відсортованими інстансами (і є тест, що ``is_sorted`` ловить
  непорядок);
* крайові випадки: порожній масив, один елемент, ``x`` менший за ``min`` /
  більший за ``max``, ``x`` на першій / останній позиції.

Запуск::

    pytest                       # якщо встановлено pytest
    python tests/test_core.py    # без pytest (вбудований раннер)
"""

from __future__ import annotations

import bisect
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binary_search import (  # noqa: E402
    binary_search,
    binary_search_recursive,
    binary_search_steps,
    count_steps,
    is_sorted,
    lower_bound,
    upper_bound,
)

# --- навчальні інстанси (усі ВІДСОРТОВАНІ — передумова двійкового пошуку) -----
MAIN = [1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]
CONSPECT = [2, 3, 4, 10, 40]
DUPLICATES = [1, 2, 2, 2, 3, 4]
ALL_EQUAL = [7, 7, 7, 7]
WITH_NEG = [-5, -2, 0, 1, 3, 8]
SINGLE = [42]
EMPTY = []
INSTANCES = [MAIN, CONSPECT, DUPLICATES, ALL_EQUAL, WITH_NEG, SINGLE, EMPTY, [1, 2]]


def _targets(arr):
    """Набір цілей для масиву: усі його значення + кілька відсутніх (краї та середина)."""
    present = list(dict.fromkeys(arr))
    absent = []
    if arr:
        absent = [arr[0] - 1, arr[-1] + 1]
        for a, b in zip(arr, arr[1:]):
            if b - a > 1:
                absent.append(a + 1)
    else:
        absent = [0, 5, -3]
    return present + absent


def test_all_instances_are_sorted():
    """Передумова: усі навчальні інстанси справді відсортовані."""
    for arr in INSTANCES:
        assert is_sorted(arr), arr


def test_search_returns_valid_index_or_minus_one():
    """binary_search: -1 для відсутнього, інакше індекс, де значення == x."""
    for arr in INSTANCES:
        for x in _targets(arr):
            r = binary_search(arr, x)
            if x in arr:
                assert r != -1 and arr[r] == x, (arr, x, r)
            else:
                assert r == -1, (arr, x, r)


def test_matches_linear_scan():
    """Результат збігається з лінійним скануванням на ВІДСОРТОВАНИХ даних."""
    for arr in INSTANCES:
        for x in _targets(arr):
            found = binary_search(arr, x) != -1
            assert found == (x in arr), (arr, x)


def test_recursive_matches_iterative():
    """Рекурсивний варіант дає той самий результат, що й ітеративний."""
    for arr in INSTANCES:
        for x in _targets(arr):
            assert binary_search_recursive(arr, x) == binary_search(arr, x), (arr, x)


def test_bounds_match_bisect():
    """lower_bound / upper_bound = bisect_left / bisect_right (зокрема на дублікатах)."""
    for arr in INSTANCES:
        for x in _targets(arr):
            assert lower_bound(arr, x) == bisect.bisect_left(arr, x), (arr, x)
            assert upper_bound(arr, x) == bisect.bisect_right(arr, x), (arr, x)


def test_bounds_bracket_all_occurrences():
    """[lower_bound, upper_bound) охоплює рівно всі входження x."""
    arr = DUPLICATES  # [1, 2, 2, 2, 3, 4]
    lo, hi = lower_bound(arr, 2), upper_bound(arr, 2)
    assert (lo, hi) == (1, 4)
    assert arr[lo:hi] == [2, 2, 2]
    assert hi - lo == arr.count(2)
    # базовий пошук повертає ЯКИЙСЬ індекс зі збігів — у межах [lo, hi)
    r = binary_search(arr, 2)
    assert lo <= r < hi and arr[r] == 2


def test_step_count_within_log_bound():
    """Кількість кроків не перевищує ⌊log2 n⌋ + 1."""
    for arr in INSTANCES:
        n = len(arr)
        bound = (math.floor(math.log2(n)) + 1) if n else 0
        for x in _targets(arr):
            assert count_steps(arr, x) <= bound, (arr, x, count_steps(arr, x), bound)


def test_best_case_single_step():
    """Найкращий випадок: target = перший обчислений mid → рівно 1 крок."""
    # перший mid для MAIN (n=11): (10+0)//2 = 5 → arr[5] = 12
    assert count_steps(MAIN, 12) == 1
    assert binary_search(MAIN, 12) == 5


def test_known_instances_exact():
    """Точні відповіді з конспекту (індекси й кількість кроків)."""
    assert binary_search(MAIN, 15) == 6 and count_steps(MAIN, 15) == 3
    assert binary_search(MAIN, 18) == 7 and count_steps(MAIN, 18) == 4
    assert binary_search(CONSPECT, 10) == 3
    assert binary_search(MAIN, 11) == -1   # відсутній


def test_edge_cases():
    """Крайові випадки: порожній, один елемент, краї, поза межами."""
    assert binary_search(EMPTY, 1) == -1
    assert count_steps(EMPTY, 1) == 0
    assert binary_search(SINGLE, 42) == 0
    assert binary_search(SINGLE, 41) == -1
    assert binary_search(SINGLE, 43) == -1
    # перша / остання позиція
    assert binary_search(MAIN, MAIN[0]) == 0
    assert binary_search(MAIN, MAIN[-1]) == len(MAIN) - 1
    # менше за min / більше за max
    assert binary_search(MAIN, MAIN[0] - 100) == -1
    assert binary_search(MAIN, MAIN[-1] + 100) == -1
    # межі на порожньому / краях
    assert lower_bound(EMPTY, 5) == 0 and upper_bound(EMPTY, 5) == 0
    assert lower_bound(MAIN, MAIN[0] - 1) == 0
    assert upper_bound(MAIN, MAIN[-1] + 1) == len(MAIN)


def test_input_not_mutated_by_steps():
    """binary_search_steps працює над копією — вхідний список не змінюється."""
    arr = list(MAIN)
    binary_search_steps(arr, 15)
    assert arr == MAIN


def test_journal_consistency():
    """Журнал подій внутрішньо узгоджений (на ньому стоять усі візуалізації)."""
    result, events = binary_search_steps(MAIN, 15)
    assert events[0]["kind"] == "init"
    assert events[0]["array"] == MAIN
    assert events[0]["steps"] == 0
    assert events[-1]["kind"] == "final"
    assert events[-1]["result"] == result == 6

    probes = [e for e in events if e["kind"] in ("probe", "found")]
    # кожне порівняння збільшує лічильник кроків рівно на 1, монотонно
    prev = 0
    for e in events:
        assert e["steps"] >= prev
        prev = e["steps"]
    assert events[-1]["steps"] == len(probes)

    # рівно одна подія found, decision/compare узгоджені з arr[mid] та x
    for e in probes:
        v, x, mid = e["value"], e["target"], int(e["mid"])
        assert v == MAIN[mid]
        if e["kind"] == "found":
            assert v == x and e["decision"] == "found"
        elif e["compare"] == "lt":
            assert v < x and e["decision"] == "right"
        else:
            assert v > x and e["decision"] == "left"


def test_not_found_journal_has_empty_window():
    """Для відсутнього елемента журнал завершується порожнім вікном (low > high)."""
    result, events = binary_search_steps(MAIN, 11)
    assert result == -1
    nf = [e for e in events if e["kind"] == "not_found"]
    assert len(nf) == 1
    assert nf[0]["low"] > nf[0]["high"]


def test_is_sorted_detects_disorder():
    """is_sorted ловить непорядок (передумова коректності пошуку)."""
    assert is_sorted([1, 2, 3, 3, 4])
    assert is_sorted([])
    assert is_sorted([5])
    assert not is_sorted([1, 3, 2])
    assert not is_sorted([5, 4, 3, 2, 1])
    # на невідсортованому вході пошук НЕ гарантує коректності — демонструємо:
    unsorted = [5, 1, 4, 2, 8, 3]
    assert not is_sorted(unsorted)
    # 8 у масиві Є, але двійковий пошук його може «загубити» (поведінка не гарантована)
    assert (binary_search(unsorted, 8) == -1) or (unsorted[binary_search(unsorted, 8)] == 8)


def test_random_sorted_arrays_match_sorted_index():
    """Серія випадкових ВІДСОРТОВАНИХ масивів: звірка з лінійним скануванням і bisect."""
    rng = random.Random(20260618)
    for _ in range(500):
        n = rng.randint(0, 40)
        arr = sorted(rng.randint(-30, 30) for _ in range(n))
        for _ in range(6):
            x = rng.randint(-35, 35)
            r = binary_search(arr, x)
            # коректність: -1 ⇔ відсутній; інакше значення на індексі дорівнює x
            assert (r == -1) == (x not in arr), (arr, x, r)
            if r != -1:
                assert arr[r] == x
            # рекурсія, межі, кількість кроків
            assert binary_search_recursive(arr, x) == r
            assert lower_bound(arr, x) == bisect.bisect_left(arr, x)
            assert upper_bound(arr, x) == bisect.bisect_right(arr, x)
            bound = (math.floor(math.log2(n)) + 1) if n else 0
            assert count_steps(arr, x) <= bound


def _run_without_pytest():
    """Мінімальний раннер на випадок, якщо pytest не встановлено."""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {test.__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)
