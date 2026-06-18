"""Приклад 5 — покрокова візуалізація «код ↔ масив».

Кожен крок = рядок із двох панелей: ліворуч код алгоритму з **підсвіченими
активними рядками** (колір показує, яка гілка спрацювала), праворуч — **ряд
комірок** із вікном ``[low..high]`` саме на цьому кроці. Логіку див. у
``binary_search/walkthrough.py``.

Будуємо це для основного інстансу (шукаємо 15) і генеруємо два артефакти:

* **статичну сітку** (``code_steps_intro.png``) — лише «розв'язки» (старт +
  кожна гілка відкидання/знаходження + підсумок);
* **повну анімацію** (``code_walk_intro.gif`` + ``.mp4``) — з проміжними кадрами
  «обчислюємо mid, порівнюємо arr[mid] з x?».

Запуск:  ``python examples/05_code_walkthrough.py``      (uk → docs/images/)
         ``python examples/05_code_walkthrough.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim, save_figure
from _searches import INTRO

import matplotlib.pyplot as plt  # noqa: E402

from binary_search.i18n import t  # noqa: E402
from binary_search.visualization import configure_style  # noqa: E402
from binary_search.walkthrough import (  # noqa: E402
    build_steps,
    draw_code_walkthrough_grid,
    pick_illustrative,
    render_code_step,
)

EXAMPLE = INTRO

# Тривалість кадру анімації за типом кроку (мс): «розв'язки» тримаємо довше,
# проміжні кадри «перевірка» — коротше (вони лише створюють інтригу).
_DUR = {"init": 1500, "test": 1000, "right": 1500, "left": 1500,
        "found": 2600, "notfound": 2200, "final": 2800}


def main() -> None:
    configure_style()
    print(t("Генерую покрокові панелі «код ↔ масив»…"))

    steps = build_steps(EXAMPLE.array, EXAMPLE.target)

    # 1) статична сітка: старт + кожна гілка відкидання/знаходження + підсумок
    shown = pick_illustrative(steps)
    grid = draw_code_walkthrough_grid(
        shown, t("Код ↔ масив: один рядок на кожен крок"))
    save_figure(grid, "code_steps_intro.png")
    plt.close(grid)
    print(t("  {name}: сітка, {n} рядків").format(name="code_steps_intro", n=len(shown)))

    # 2) повна анімація (із кадрами «обчислюємо mid, порівнюємо arr[mid] з x?»)
    figures = [render_code_step(s) for s in steps]
    durations = [_DUR.get(s["kind"], 1000) for s in steps]
    save_anim(figures, "code_walk_intro", durations)
    print(t("  {name}: анімація, {n} кадрів").format(name="code_walk_intro", n=len(figures)))

    print_saved_location()


if __name__ == "__main__":
    main()
