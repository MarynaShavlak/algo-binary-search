"""Приклад 2 — логарифм і складність :math:`O(\\log n)`.

Пояснює, звідки в двійковому пошуку береться логарифм (скільки разів поділити
``n`` навпіл до 1), друкує кількість кроків для різних ``n`` (подвоєння ``n``
додає лише ОДИН крок) і малює два ключові рисунки:

* пояснення логарифма (послідовність ``n → n/2 → … → 1``);
* графік ``n`` проти ``log₂ n`` — відтворення фігури з конспекту (лінійний
  пошук синій, двійковий зелений).

Явно контрастує з лінійним пошуком (репозиторій ``algo-linear-search``):
невпорядковані дані — :math:`O(n)`, відсортовані — :math:`O(\\log n)`.

Запуск:  ``python examples/02_complexity.py``      (українською → docs/images/)
         ``python examples/02_complexity.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from math import floor, log2

from _common import print_saved_location, save_figure
from _searches import ABSENT, BEST, FOUR_STEPS, INTRO

from binary_search.core import binary_search, count_steps  # noqa: E402
from binary_search.i18n import t  # noqa: E402
from binary_search.visualization import (  # noqa: E402
    configure_style,
    draw_cases,
    draw_linear_vs_binary,
    draw_log_explainer,
)


def main() -> None:
    configure_style()

    print(t("Логарифм і складність двійкового пошуку"))
    print()
    print(t("Логарифм — це степінь, у який підносимо 2, щоб отримати число:"))
    # суто символьні рядки (без кирилиці) — однакові обома мовами
    print("  log₂(8) = 3      (2³ = 8)")
    print("  log₂(16) = 4     (2⁴ = 16)")
    print("  log₂(1024) = 10  (2¹⁰ = 1024)")
    print()

    print(t("Подвоєння n додає двійковому пошуку лише ОДИН крок:"))
    for n in (10, 100, 1000, 10_000, 100_000, 1_000_000):
        worst = floor(log2(n)) + 1
        print(t("  n = {n:>9} → до {s} кроків (двійковий) проти {n} (лінійний)").format(
            n=n, s=worst))
    print()
    print(t("Контраст із лінійним пошуком: невпорядковані O(n) проти відсортованих O(log n)."))
    print()

    # 1) пояснення логарифма: скільки халвінгів n → 1
    save_figure(draw_log_explainer(16), "log_explainer.png")

    # 2) графік порівняння лінійного та двійкового пошуку (відтворення конспекту)
    save_figure(draw_linear_vs_binary(20), "linear_vs_binary.png")

    # 3) аналіз випадків: найкращий / основний / 4 кроки / відсутній
    cases = []
    for case in (BEST, INTRO, FOUR_STEPS, ABSENT):
        r = binary_search(case.array, case.target)
        cases.append({
            "array": case.array,
            "target": case.target,
            "label": f"{case.note}",
            "result": r,
            "steps": count_steps(case.array, case.target),
        })
    save_figure(draw_cases(cases), "cases.png")

    print(t("Збережено: пояснення логарифма та графік «лінійний проти двійкового»."))
    print_saved_location()


if __name__ == "__main__":
    main()
