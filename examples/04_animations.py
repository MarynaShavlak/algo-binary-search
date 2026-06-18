"""Приклад 4 — GIF/MP4-анімації двійкового пошуку для README.

Показує АЛГОРИТМ У РУСІ: вікно ``[low..high]`` звужується вдвічі крок за кроком,
проба ``mid`` стрибає в нову середину, відкинуті половини гаснуть. По одному
кадру на кожну подію журналу.

1. ``search_intro`` — основний випадок: шукаємо 15, знайдено за 3 кроки;
2. ``search_best`` — знайдено рано: 12 — це перший ``mid`` (1 крок, :math:`O(1)`);
3. ``search_absent`` — відсутній елемент: повний спуск ``log n`` до ``-1``
   (вікно стискається до порожнього, ``low > high``).

Запуск:  ``python examples/04_animations.py``      (uk → docs/images/)
         ``python examples/04_animations.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim
from _searches import ABSENT, BEST, INTRO

from binary_search.core import binary_search_steps  # noqa: E402
from binary_search.i18n import t  # noqa: E402
from binary_search.visualization import configure_style, draw_binary_step  # noqa: E402

# Тривалість кадру за типом події (мс): розв'язки тримаємо довше.
_DUR = {"init": 1300, "probe": 1150, "found": 2400, "not_found": 2000, "final": 2600}


def animate(case, name: str) -> None:
    """GIF/MP4: кадр головного кроку на кожну подію журналу."""
    _, events = binary_search_steps(case.array, case.target)
    figures = [draw_binary_step(e) for e in events]
    durations = [_DUR.get(e["kind"], 1000) for e in events]
    save_anim(figures, name, durations)
    print(t("  {name}: {n} кадрів").format(name=name, n=len(figures)))


def main() -> None:
    configure_style()
    print(t("Генерую GIF/MP4-анімації двійкового пошуку…"))

    # імена — БЕЗ розширення: save_anim сам додасть .gif (+ .mp4 за наявності ffmpeg)
    animate(INTRO, "search_intro")      # основний випадок (3 кроки)
    animate(BEST, "search_best")        # знайдено рано (1 крок)
    animate(ABSENT, "search_absent")    # відсутній — повний спуск до -1

    print_saved_location()


if __name__ == "__main__":
    main()
