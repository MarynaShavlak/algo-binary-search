"""Приклад 6 — ПОВНЕ покрокове трасування основного інстансу (шукаємо 15).

На відміну від прикладу 05 (де панелі «код ↔ масив» зведено в одну сітку), тут
кожен кадр зберігається **окремим зображенням** і супроводжується детальним
текстовим поясненням. Для основного випадку це рівно **8 кадрів**: старт (1) +
по два кадри на кожен із 3 кроків (обчислення mid+порівняння та відкидання
половини/знаходження) + результат (1).

Окрім картинок, приклад САМ генерує markdown-фрагмент усіх кадрів і вставляє
його в README між маркерами ``<!-- WALKTHROUGH:START -->`` і
``<!-- WALKTHROUGH:END -->`` (для ``uk`` — у ``README.md``, для ``en`` — у
``README.en.md``). Усі числа (low/high/mid, значення, лічильник кроків) беруться
з журналу подій :func:`binary_search.core.binary_search_steps` — **єдиного
джерела правди**; повторний запуск дає байтово той самий результат.

Запуск:  ``python examples/06_full_walkthrough.py``      (uk → docs/images/walkthrough/)
         ``python examples/06_full_walkthrough.py en``   (en → docs/images/en/walkthrough/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import IMG_DIR, LANG, print_saved_location, save_figure

import os

import matplotlib.pyplot as plt  # noqa: E402

from _searches import INTRO  # noqa: E402

from binary_search.core import binary_search_steps  # noqa: E402
from binary_search.visualization import array_str, configure_style, format_value  # noqa: E402
from binary_search.walkthrough import build_steps, render_code_step  # noqa: E402

EXAMPLE = INTRO
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SUBDIR = "walkthrough"
# Префікс шляху до зображень у README (залежить від мови).
_IMG_PREFIX = ("docs/images/en/" if LANG == "en" else "docs/images/") + _SUBDIR + "/"
_README = "README.en.md" if LANG == "en" else "README.md"
_START, _END = "<!-- WALKTHROUGH:START -->", "<!-- WALKTHROUGH:END -->"

# Текстові шаблони пояснень — окремо для кожної мови (обидва переклади тут, тож
# блок повністю самодостатній і байтово-стабільний). Підписи зображень (alt)
# беруться з title знімка, який build_steps уже переклав поточною мовою.
_TEXT = {
    "uk": {
        "step": "Крок",
        "generating": "Генерую повне покрокове трасування «код ↔ масив»…",
        "saved": "  збережено {n} кадрів у {sub}",
        "readme": "  README-блок ({doc}) оновлено між маркерами WALKTHROUGH.",
        "init": (
            "Початкове вікно охоплює весь масив `{arr}`: `low = 0`, `high = {hi}`. "
            "Шукаємо `{x}`. Усі комірки активні (блакитні), число під коміркою — "
            "індекс. У коді підсвічено ініціалізацію `low`/`high`."
        ),
        "test": (
            "Крок {k}. Вікно `[low={lo}, high={hi}]`. Обчислюємо середину "
            "`mid = (high + low) // 2 = {m}`; проба `arr[{m}] = {v}` (рожева). "
            "Підсвічено `mid = …` і `if arr[mid] < x`. Порівнюємо `{v}` з `x = {x}`."
        ),
        "right": (
            "`arr[{m}] = {v} < {x}`: шукане більше, отже воно **праворуч**. "
            "Відкидаємо ліву половину (червоні комірки з ✗) — встановлюємо "
            "`low = mid + 1 = {nlow}`. Вікно звузилось удвічі. Кроків: {k}."
        ),
        "left": (
            "`arr[{m}] = {v} > {x}`: шукане менше, отже воно **ліворуч**. "
            "Відкидаємо праву половину (червоні комірки з ✗) — встановлюємо "
            "`high = mid - 1 = {nhigh}`. Вікно звузилось удвічі. Кроків: {k}."
        ),
        "found": (
            "`arr[{m}] = {v} = {x}`: збіг! Комірка зелена, повертаємо індекс `{m}`. "
            "Підсвічено гілку `else: return mid`. Усього кроків: {k}."
        ),
        "notfound": (
            "Тепер `low = {lo} > high = {hi}`: діапазон порожній, перевіряти більше "
            "нема де. Елемента в масиві немає — цикл завершується."
        ),
        "final_found": (
            "Результат: `{x}` знайдено на індексі `{i}` за {k} кроків. "
            "Підсвічено `return mid`."
        ),
        "final_miss": (
            "Результат: `{x}` у масиві немає — повертаємо `-1` за {k} кроків. "
            "Підсвічено `return -1`."
        ),
    },
    "en": {
        "step": "Step",
        "generating": "Generating the full step-by-step code ↔ array trace…",
        "saved": "  saved {n} frames to {sub}",
        "readme": "  README block ({doc}) updated between the WALKTHROUGH markers.",
        "init": (
            "The initial window spans the whole array `{arr}`: `low = 0`, "
            "`high = {hi}`. We search for `{x}`. All cells are active (blue); the "
            "number below a cell is its index. In the code, the `low`/`high` "
            "initialization is highlighted."
        ),
        "test": (
            "Step {k}. Window `[low={lo}, high={hi}]`. We compute the middle "
            "`mid = (high + low) // 2 = {m}`; the probe is `arr[{m}] = {v}` (pink). "
            "`mid = …` and `if arr[mid] < x` are highlighted. We compare `{v}` with "
            "`x = {x}`."
        ),
        "right": (
            "`arr[{m}] = {v} < {x}`: the target is larger, so it is on the **right**. "
            "We drop the left half (red cells with ✗) — set `low = mid + 1 = {nlow}`. "
            "The window halved. Steps: {k}."
        ),
        "left": (
            "`arr[{m}] = {v} > {x}`: the target is smaller, so it is on the **left**. "
            "We drop the right half (red cells with ✗) — set `high = mid - 1 = {nhigh}`. "
            "The window halved. Steps: {k}."
        ),
        "found": (
            "`arr[{m}] = {v} = {x}`: a match! The cell turns green, we return index "
            "`{m}`. The `else: return mid` branch is highlighted. Total steps: {k}."
        ),
        "notfound": (
            "Now `low = {lo} > high = {hi}`: the range is empty, there is nowhere left "
            "to look. The element is not in the array — the loop ends."
        ),
        "final_found": (
            "Result: `{x}` is found at index `{i}` in {k} steps. `return mid` is "
            "highlighted."
        ),
        "final_miss": (
            "Result: `{x}` is not in the array — we return `-1` in {k} steps. "
            "`return -1` is highlighted."
        ),
    },
}
T = _TEXT[LANG]


def explain(step: dict) -> str:
    """Текстове пояснення кадру — усі числа з події журналу (`step['event']`)."""
    kind, ev = step["kind"], step["event"]
    x = format_value(ev["target"])
    if kind == "init":
        return T["init"].format(arr=array_str(ev["array"]), hi=ev["high"], x=x)
    if kind == "test":
        return T["test"].format(k=ev["steps"], lo=ev["low"], hi=ev["high"],
                                m=ev["mid"], v=format_value(ev["value"]), x=x)
    if kind == "right":
        return T["right"].format(m=ev["mid"], v=format_value(ev["value"]), x=x,
                                 nlow=int(ev["mid"]) + 1, k=ev["steps"])
    if kind == "left":
        return T["left"].format(m=ev["mid"], v=format_value(ev["value"]), x=x,
                                nhigh=int(ev["mid"]) - 1, k=ev["steps"])
    if kind == "found":
        return T["found"].format(m=ev["mid"], v=format_value(ev["value"]), x=x,
                                 k=ev["steps"])
    if kind == "notfound":
        return T["notfound"].format(lo=ev["low"], hi=ev["high"])
    # final
    if int(ev["result"]) >= 0:
        return T["final_found"].format(x=x, i=ev["result"], k=ev["steps"])
    return T["final_miss"].format(x=x, k=ev["steps"])


def build_markdown(frames: list) -> str:
    """Markdown-фрагмент усіх кадрів: підзаголовок + зображення + пояснення."""
    parts = []
    for nn, step in enumerate(frames):
        img = f"{_IMG_PREFIX}step_{nn:02d}.png"
        alt = step["title"]
        parts.append(
            f"#### {T['step']} {nn:02d}\n\n"
            f"![{alt}]({img})\n\n"
            f"{explain(step)}")
    return "\n\n".join(parts) + "\n"


def update_readme(block: str) -> str:
    """Ідемпотентно вставляє ``block`` між маркерами WALKTHROUGH у README."""
    path = os.path.join(_ROOT, _README)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if _START not in text or _END not in text:
        raise SystemExit(f"маркери {_START}/{_END} не знайдено у {_README}")
    head = text.split(_START, 1)[0]
    tail = text.split(_END, 1)[1]
    new_text = f"{head}{_START}\n\n{block}\n{_END}{tail}"
    if new_text != text:                      # не торкаємось файлу, якщо нічого не змінилось
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_text)
    return path


def main() -> None:
    configure_style()
    print(T["generating"])

    arr = EXAMPLE.array
    target = EXAMPLE.target

    # журнал подій — єдине джерело правди; з нього ж build_steps робить знімки
    _, events = binary_search_steps(arr, target)
    steps = build_steps(arr, target)
    frames = list(steps)  # повне трасування: усі кадри (включно з «перевірка»)

    # очікуваний порядок кадрів — рівно з порядку подій журналу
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

    assert len(frames) == len(expected), (
        f"очікували {len(expected)} кадрів, отримали {len(frames)}")
    assert [f["kind"] for f in frames] == expected, \
        "порядок кадрів не збігається з порядком подій журналу"

    # 1) кожен кадр — окремим файлом docs/images[/en]/walkthrough/step_NN.png
    for nn, step in enumerate(frames):
        fig = render_code_step(step)
        save_figure(fig, f"{_SUBDIR}/step_{nn:02d}.png")
        plt.close(fig)
    print(T["saved"].format(n=len(frames), sub=os.path.join(_SUBDIR, "")))

    # 2) авто-генерація README-блоку (ідемпотентно, між маркерами)
    block = build_markdown(frames)
    update_readme(block)
    print(T["readme"].format(doc=_README))

    print_saved_location()


if __name__ == "__main__":
    main()
