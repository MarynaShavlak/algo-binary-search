"""Приклад 0 — інтуїція двійкового пошуку.

Ілюстрації для розділу «Інтуїція» README: що взагалі робить метод (на
**відсортованих** даних дивимось у середину діапазону й відкидаємо половину) і
звідки береться швидкість (як у грі «вгадай число»: щоразу називаємо середину й
відкидаємо половину можливих значень). Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/00_intuition.py``      (українською → docs/images/)
         ``python examples/00_intuition.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _searches import INTRO

from binary_search.core import binary_search_steps  # noqa: E402
from binary_search.i18n import t  # noqa: E402
from binary_search.visualization import (  # noqa: E402
    configure_style,
    draw_binary_step,
    draw_intuition,
)


def main() -> None:
    configure_style()

    # 1) інтуїція «вгадай число 1–100»: щоразу називаємо середину й відкидаємо половину
    save_figure(draw_intuition(73, 100), "intuition_guess.png")

    # 2) одне звуження вікна на відсортованому масиві: перевірили середину → відкинули половину
    _, events = binary_search_steps(INTRO.array, INTRO.target)
    first_probe = next(e for e in events if e["kind"] in ("probe", "found"))
    save_figure(draw_binary_step(first_probe), "intuition_window.png")

    print(t("Збережено рисунки інтуїції: відсортований масив і вгадування числа поділом навпіл."))
    print_saved_location()


if __name__ == "__main__":
    main()
