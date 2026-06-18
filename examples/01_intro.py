"""Приклад 1 — основний інстанс ``[1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]``, шукаємо 15.

Відтворює весь покроковий розбір із README: сигнатурний кадр вікна, кадри
кожного кроку (вікно халвиться), зведену «драбинку» еволюції та підсумок (індекс
6 за 3 кроки). Друкує таблицю кроків ``low/high/mid/arr[mid]/x/знайдено?`` і
програмний приклад-драйвер із конспекту (пошук 10 у ``[2, 3, 4, 10, 40]`` →
``Element is present at index 3``) — усе це дослівно йде в README у ```text-блоки.
Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/01_intro.py``      (українською → docs/images/)
         ``python examples/01_intro.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _searches import CONSPECT, FOUR_STEPS, INTRO

from binary_search.core import (  # noqa: E402
    binary_search,
    binary_search_recursive,
    binary_search_steps,
)
from binary_search.i18n import t  # noqa: E402
from binary_search.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_binary_step,
    draw_search_window,
    draw_window_evolution,
    format_value,
    print_result,
    steps_table,
)

EXAMPLE = INTRO


def konspekt_driver() -> None:
    """Дослівний приклад-драйвер із конспекту — друкує «Element is present at index 3»."""
    arr = [2, 3, 4, 10, 40]
    x = 10
    result = binary_search(arr, x)
    if result != -1:
        print(f"Element is present at index {result}")
    else:
        print("Element is not present in array")


def main() -> None:
    configure_style()
    arr = EXAMPLE.array
    target = EXAMPLE.target

    # алгоритм із журналом подій
    result, events = binary_search_steps(arr, target)
    steps = events[-1]["steps"]

    print(t("Покроковий розбір: шукаємо {x} у масиві {arr}").format(
        x=format_value(target), arr=array_str(arr)))
    print(t("Журнал: {n} подій, {c} кроків.").format(n=len(events), c=steps))
    print()

    # таблиця кроків (саме вона дослівно наведена в README)
    print(t("Таблиця кроків (low/high/mid/arr[mid]/x/знайдено?):"))
    print(steps_table(events))
    print()

    # підсумок (вхід / шукане / результат)
    print_result(events)
    print()

    # програмний приклад-драйвер із конспекту (байт-у-байт у README)
    print(t("Приклад-драйвер із конспекту:"))
    konspekt_driver()
    print()

    # 1) сигнатурний кадр: відсортований масив, усе вікно [low..high] активне
    save_figure(draw_search_window(arr, target=target), "array_intro.png")

    # 2) кадр кожного кроку: вікно халвиться, mid стрибає в нову середину
    step_events = [e for e in events if e["kind"] in ("probe", "found")]
    for k, e in enumerate(step_events):
        save_figure(draw_binary_step(e), f"step_intro_{k}.png")

    # 3) зведена «драбинка» еволюції — вікно звужується вдвічі щокроку
    save_figure(draw_window_evolution(events), "evolution_intro.png")

    # 4) підсумковий кадр (знайдено на індексі 6)
    save_figure(draw_binary_step(events[-1]), "result_intro.png")

    # 5) той самий масив, шукаємо 18 → 4 кроки (підказка конспекту)
    _, events18 = binary_search_steps(FOUR_STEPS.array, FOUR_STEPS.target)
    print(t("Покроковий розбір: шукаємо {x} у масиві {arr}").format(
        x=format_value(FOUR_STEPS.target), arr=array_str(FOUR_STEPS.array)))
    print(steps_table(events18))
    print()

    # 6) звірка: ітеративний, рекурсивний і sorted-індекс збігаються
    expected = arr.index(target) if target in arr else -1
    assert result == expected, (result, expected)
    assert binary_search_recursive(arr, target) == result
    assert binary_search(CONSPECT.array, CONSPECT.target) == 3
    print(t("Звірка: binary_search, рекурсія та sorted-індекс дають однаковий результат ✓"))

    print_saved_location()


if __name__ == "__main__":
    main()
