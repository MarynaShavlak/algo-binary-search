"""Smoke-тести: візуалізація, збірка GIF та i18n виконуються без помилок.

На відміну від ``test_core.py`` (який перевіряє ЧИСЛА), ці тести не звіряють
«правильність картинки» — лише що кожна функція малювання повертає фігуру й не
кидає винятків, що ``save_gif`` збирає валідний GIF, що панелі «код ↔ масив»
будуються, інваріант повного трасування тримається, а ВСІ кириличні підписи
пакета мають англійський переклад (аудит ``missing_translations``).

Потребують ``matplotlib`` і ``pillow``.

Запуск::

    pytest
    python tests/test_smoke.py    # вбудований раннер, без pytest
"""

from __future__ import annotations

import os
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")  # без графічного дисплея — ДО імпорту pyplot

import matplotlib.pyplot as plt  # noqa: E402

# корінь репозиторію та examples/ у sys.path
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_ROOT, os.path.join(_ROOT, "examples")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from binary_search.animation import save_animation, save_gif  # noqa: E402
from binary_search.core import binary_search_steps  # noqa: E402
from binary_search.i18n import missing_translations, set_lang  # noqa: E402
from binary_search.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_binary_step,
    draw_cases,
    draw_intuition,
    draw_linear_vs_binary,
    draw_log_explainer,
    draw_search_window,
    draw_window_evolution,
    print_result,
    step_caption,
    step_summary,
    step_title,
    steps_table,
)
from binary_search.walkthrough import (  # noqa: E402
    build_steps,
    code_legend_handles,
    draw_code_walkthrough_grid,
    pick_illustrative,
    render_code_step,
)

_MAIN = [1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]
_DUP = [1, 2, 2, 2, 3, 4]


def _cases():
    return [
        {"array": _MAIN, "target": 12, "label": "best", "result": 5, "steps": 1},
        {"array": _MAIN, "target": 15, "label": "main", "result": 6, "steps": 3},
        {"array": _MAIN, "target": 11, "label": "absent", "result": -1, "steps": 4},
    ]


def test_draw_functions_return_figures():
    """Кожна функція малювання відпрацьовує без винятків і дає фігуру."""
    configure_style()
    _, found = binary_search_steps(_MAIN, 15)
    _, absent = binary_search_steps(_MAIN, 11)
    kinds = {e["kind"] for e in found} | {e["kind"] for e in absent}
    assert {"init", "probe", "found", "not_found", "final"} <= kinds

    figures = [
        draw_search_window(_MAIN, target=15),
        draw_search_window(_DUP, target=2, low=1, high=3, found=2),
        draw_window_evolution(found),
        draw_window_evolution(absent),     # містить порожнє вікно (not_found)
        draw_log_explainer(16),
        draw_linear_vs_binary(20),
        draw_intuition(73, 100),
        draw_cases(_cases()),
    ]
    # головний кадр кроку — для всіх типів подій (знайдено + відсутній)
    figures.extend(draw_binary_step(e) for e in found)
    figures.extend(draw_binary_step(e) for e in absent)
    for fig in figures:
        assert fig is not None
        plt.close(fig)


def test_steps_table_and_texts():
    """Таблиця кроків і текстові підписи містять очікувані значення."""
    _, found = binary_search_steps(_MAIN, 15)
    table = steps_table(found)
    assert "low" in table and "high" in table and "mid" in table
    assert "arr[mid]" in table
    # три кроки → три рядки даних + заголовок + роздільник
    assert len(table.splitlines()) == 2 + 3

    for e in found:
        assert step_title(e)
    probe = next(e for e in found if e["kind"] == "probe")
    assert "відкидаємо" in step_caption(probe)
    fnd = next(e for e in found if e["kind"] == "found")
    assert "збіг" in step_caption(fnd)
    assert array_str(_MAIN) == "[1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]"
    assert step_summary(found[0])
    print_result(found)


def test_window_evolution_absent_has_empty_window():
    """Еволюція для відсутнього елемента малюється (рядок порожнього вікна)."""
    _, absent = binary_search_steps(_MAIN, 11)
    assert any(e["kind"] == "not_found" for e in absent)
    fig = draw_window_evolution(absent)
    assert fig is not None
    plt.close(fig)


def test_save_gif_creates_valid_gif():
    """save_gif збирає багатокадровий GIF із кількох фігур."""
    from PIL import Image

    frames = []
    for i in range(3):
        fig, ax = plt.subplots(figsize=(2, 2))
        ax.bar([0, 1, 2], [1, i + 1, 2])   # кадри РІЗНІ, інакше GIF злив би їх в один
        ax.set_title(str(i))
        frames.append(fig)

    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "smoke.gif")
        save_gif(frames, out, [200, 200, 200])
        assert os.path.exists(out)
        with Image.open(out) as im:
            assert im.n_frames == 3
            assert im.info.get("loop") == 0


def test_save_gif_rejects_empty():
    """Порожній список кадрів має давати зрозумілий ValueError, а не падати глибше."""
    with tempfile.TemporaryDirectory() as d:
        raised = False
        try:
            save_gif([], os.path.join(d, "x.gif"), 100)
        except ValueError:
            raised = True
        assert raised, "save_gif мав кинути ValueError на порожньому списку"


def test_save_animation_writes_gif_and_maybe_mp4():
    """save_animation: GIF збирається ЗАВЖДИ; MP4 — лише якщо доступний ffmpeg."""
    from PIL import Image

    frames = []
    for i in range(3):
        fig, ax = plt.subplots(figsize=(2.5, 2))   # непарні пікселі — перевірка парного паддингу MP4
        ax.bar([0, 1, 2], [1, i + 1, 2])
        ax.set_title(str(i))
        frames.append(fig)

    with tempfile.TemporaryDirectory() as d:
        gif = os.path.join(d, "anim.gif")
        mp4 = os.path.join(d, "anim.mp4")
        result = save_animation(frames, gif, [200, 200, 200], mp4_path=mp4)

        assert os.path.exists(gif)                  # GIF — гарантований формат
        with Image.open(gif) as im:
            assert im.n_frames == 3
        # MP4 — best-effort: якщо ffmpeg є, save_animation повертає шлях і файл існує;
        # якщо немає — повертає None і GIF усе одно зібрано (білд не падає).
        if result is not None:
            assert result == mp4
            assert os.path.exists(mp4) and os.path.getsize(mp4) > 0


def test_walkthrough_builds_and_renders():
    """walkthrough «код ↔ масив»: журнал будується, обидва рівні рендеряться."""
    steps = build_steps(_MAIN, 15)
    kinds = {s["kind"] for s in steps}
    assert {"init", "test", "right", "left", "found", "final"} <= kinds
    assert any(s["hl"] for s in steps)          # десь є підсвічування рядків коду

    shown = pick_illustrative(steps)
    assert len(shown) < len(steps)              # кадри «перевірка» у сітку не входять
    grid = draw_code_walkthrough_grid(shown, "t")
    assert grid is not None
    plt.close(grid)
    frame = render_code_step(steps[1])
    assert frame is not None
    plt.close(frame)
    assert len(code_legend_handles()) == 4


def test_full_walkthrough_frames_match_journal():
    """Повне трасування INTRO (шукаємо 15): рівно 8 кадрів, порядок із журналу.

    Це інваріант, на якому стоїть приклад ``examples/06_full_walkthrough.py``
    (старт + по 2 кадри на кожен із 3 кроків + результат) і авто-блок у README.
    """
    _, events = binary_search_steps(_MAIN, 15)
    steps = build_steps(_MAIN, 15)
    assert len(steps) == 8

    expected = ["init"]
    for e in events[1:]:
        if e["kind"] == "probe":
            expected.append("test")
            expected.append("right" if e["compare"] == "lt" else "left")
        elif e["kind"] == "found":
            expected.append("test")
            expected.append("found")
        elif e["kind"] == "not_found":
            expected.append("notfound")
    expected.append("final")
    assert [s["kind"] for s in steps] == expected

    # кожен кадр несе свою сиру подію журналу (картинка й текст з одного списку)
    for s in steps:
        assert "event" in s and isinstance(s["event"], dict)
    # лічильники кадрів не спадають — збігаються з монотонним журналом
    counts = [s["event"]["steps"] for s in steps]
    assert counts == sorted(counts)


def test_absent_walkthrough_has_notfound_frame():
    """Трасування відсутнього елемента містить кадр порожнього вікна."""
    steps = build_steps(_MAIN, 11)
    assert any(s["kind"] == "notfound" for s in steps)
    assert steps[-1]["kind"] == "final"


def test_english_labels_complete():
    """Аудит i18n: ПОВНИЙ рендер у режимі en не лишає неперекладених підписів пакета.

    Прогін покриває всі гілки підписів: знайдено (відкидаємо ліву/праву, збіг),
    відсутній (порожнє вікно), дублікати, графік порівняння, пояснення логарифма,
    панелі коду й легенда. Якщо якийсь кириличний рядок не знайшов перекладу, він
    опиниться в ``missing_translations`` — і тест назве його.
    """
    set_lang("en")
    missing_translations.clear()
    try:
        _, found = binary_search_steps(_MAIN, 15)
        _, absent = binary_search_steps(_MAIN, 11)

        # текстові підсумки всіх типів подій
        for e in found + absent:
            step_summary(e)
            step_title(e)
            step_caption(e)
        print_result(found)
        steps_table(found)
        steps_table(absent)

        # усі статичні рисунки
        plt.close(draw_search_window(_MAIN, target=15))
        plt.close(draw_search_window(_DUP, target=2, low=1, high=3, found=2))
        plt.close(draw_window_evolution(found))
        plt.close(draw_window_evolution(absent))    # порожнє вікно
        plt.close(draw_log_explainer(16))
        plt.close(draw_linear_vs_binary(20))
        plt.close(draw_intuition(73, 100))
        plt.close(draw_cases(_cases()))
        for e in found + absent:
            plt.close(draw_binary_step(e))

        # панелі «код ↔ масив» (знайдено + відсутній)
        for arr, x in ((_MAIN, 15), (_MAIN, 11)):
            steps = build_steps(arr, x)
            grid = draw_code_walkthrough_grid(pick_illustrative(steps), "t")
            plt.close(grid)
            for s in steps:
                plt.close(render_code_step(s))
        code_legend_handles()

        assert not missing_translations, \
            f"бракує перекладів: {sorted(missing_translations)}"
    finally:
        set_lang("uk")
        missing_translations.clear()


def _run_without_pytest():
    """Мінімальний раннер; на відміну від ядра, ловить БУДЬ-ЯКИЙ виняток."""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as exc:  # noqa: BLE001 — smoke: будь-яка помилка = провал
            failures += 1
            print(f"FAIL  {test.__name__}: {type(exc).__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} smoke-тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)
