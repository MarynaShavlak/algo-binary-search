# -*- coding: utf-8 -*-
"""Покрокова візуалізація «код ↔ масив» для двійкового пошуку.

Кожен крок — це рядок із двох панелей: **ліворуч фрагмент коду з підсвіченими
активними рядками**, праворуч — **ряд комірок** саме в цей момент із вікном
``[low..high]`` і пробою ``mid``. Колір рядка коду кодує, що відбувається:
🟡 рядок виконується зараз (цикл / обчислення ``mid`` / перевірка), 🟦 спрацювала
гілка відкидання половини (``low = mid + 1`` / ``high = mid - 1``), 🟢 спрацювала
гілка «знайдено» (``arr[mid] == x`` → ``return mid``), 🔴 діапазон спорожнів →
``return -1``.

Три незалежні блоки + композитор:

* **журнал** (:func:`build_steps`) — переганяє журнал подій
  :func:`binary_search.core.binary_search_steps` у список **незмінних знімків** із
  мапою підсвічування та готовими аргументами панелі масиву; знає алгоритм,
  нічого не малює;
* **кодова панель** (:func:`draw_code_panel`) — малює :data:`CODE` і підсвічує
  рядки за мапою ``{індекс: колір}`` зі знімка; нічого не знає про алгоритм;
* **панель масиву** — повторно використовуємо
  :func:`binary_search.visualization.draw_window_cells`;
* **композитор** (:func:`render_code_step`, :func:`draw_code_walkthrough_grid`) —
  складає панелі в одну фігуру / у високу сітку.

Кожне порівняння дає **два знімки**: «обчислюємо ``mid``, порівнюємо ``arr[mid]``
з ``x``?» (інтрига) та «гілка спрацювала» (відкидаємо половину / знайдено).
Статична сітка показує лише розв'язки (:func:`pick_illustrative`), повна
анімація — обидва.

Двомовність: увесь видимий текст через :func:`binary_search.i18n.t`; кольори —
зі :mod:`binary_search.style`. Сам код (:data:`CODE`) — мовно-нейтральний.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence

import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from .core import binary_search_steps
from .i18n import t
from .style import (
    GREEN_TXT,
    HL_ACTIVE,
    HL_DISCARD,
    HL_FOUND,
    HL_MISS,
    MISS_COLOR,
    TEXT_DARK,
    TEXT_FORMULA,
    WINDOW,
)
from .visualization import draw_window_cells, format_value

__all__ = [
    "CODE",
    "build_steps",
    "pick_illustrative",
    "draw_code_panel",
    "render_code_step",
    "draw_code_walkthrough_grid",
    "code_legend_handles",
]

Label = Callable[[object], str]

# ---------------------------------------------------------------------------
# «Код як дані»: один елемент списку = один рядок коду. Індекси СТАБІЛЬНІ — саме
# на них посилається мапа підсвічування `hl`. Дослівно повторює базову
# реалізацію `core.binary_search` (як у конспекті).
# ---------------------------------------------------------------------------
CODE: List[str] = [
    "def binary_search(arr, x):",        # 0
    "    low = 0",                       # 1
    "    high = len(arr) - 1",           # 2
    "    while low <= high:",            # 3  ← цикл: поки вікно не порожнє
    "        mid = (high + low) // 2",   # 4  ← середина діапазону
    "        if arr[mid] < x:",          # 5  ← x праворуч?
    "            low = mid + 1",         # 6  ← відкидаємо ліву половину
    "        elif arr[mid] > x:",        # 7  ← x ліворуч?
    "            high = mid - 1",        # 8  ← відкидаємо праву половину
    "        else:",                     # 9  ← arr[mid] == x
    "            return mid",            # 10 ← знайдено → повертаємо індекс
    "    return -1",                     # 11 ← вікно спорожніло → -1
]

# Семантичні набори рядків для `hl` (значення — кольори зі style.py):
_HL_INIT = {0: HL_ACTIVE, 1: HL_ACTIVE, 2: HL_ACTIVE}   # def + ініціалізація low/high
_HL_TEST = {3: HL_ACTIVE, 4: HL_ACTIVE, 5: HL_ACTIVE}   # while + mid + перша перевірка
_HL_RIGHT = {5: HL_ACTIVE, 6: HL_DISCARD}               # arr[mid] < x → low = mid+1
_HL_LEFT = {7: HL_ACTIVE, 8: HL_DISCARD}                # arr[mid] > x → high = mid-1
_HL_FOUND = {9: HL_ACTIVE, 10: HL_FOUND}                # else → return mid
_HL_NOTFOUND = {11: HL_MISS}                            # цикл вичерпано → return -1
_HL_FINAL_FOUND = {10: HL_FOUND}                        # підсумок: знайдено
_HL_FINAL_MISS = {11: HL_MISS}                          # підсумок: не знайдено


# ---------------------------------------------------------------------------
# Блок 1 — журнал кроків (знімки НЕЗМІННІ: складаємо з копій подій core)
# ---------------------------------------------------------------------------
def build_steps(
    array: Sequence,
    target: object,
    *,
    label: Optional[Label] = None,
) -> List[Dict]:
    """Журнал знімків «код ↔ масив» для покрокових панелей.

    Кожне порівняння розгортається у два знімки: ``test`` (обчислили ``mid``,
    порівнюємо ``arr[mid]`` з ``x``) і ``right``/``left``/``found`` (гілка
    спрацювала). На початку — ``init``, наприкінці — ``final``; якщо діапазон
    спорожнів — ``notfound``. Кожен знімок містить готові аргументи для
    :func:`visualization.draw_window_cells` (``array_args``), а також **сиру
    подію** журналу :func:`binary_search.core.binary_search_steps` під ключем
    ``event`` — щоб картинка й текстове пояснення йшли з одного списку.
    """
    _, events = binary_search_steps(array, target)
    init = events[0]
    arr = init["array"]
    n = len(arr)
    x = format_value(target)

    def win(low, high, mid, found, discard) -> dict:
        return dict(array=arr, target=target, low=low, high=high, mid=mid,
                    found=found, discard=discard)

    steps: List[Dict] = [{
        "kind": "init",
        "event": init,
        "hl": dict(_HL_INIT),
        "title": t("Старт: вікно [0..{h}]").format(h=n - 1),
        "caption": t("low = 0, high = {h} — усе вікно активне").format(h=n - 1),
        "array_args": win(0, n - 1, None, None, None),
    }]

    for event in events[1:]:
        kind = event["kind"]
        if kind in ("probe", "found"):
            lo, hi, mid = int(event["low"]), int(event["high"]), int(event["mid"])
            v = format_value(event["value"])
            title = t("Крок {k}: low={lo}, high={hi}, mid={m}").format(
                k=event["steps"], lo=lo, hi=hi, m=mid)
            # 1) test: обчислили mid, порівнюємо
            steps.append({
                "kind": "test",
                "event": event,
                "hl": dict(_HL_TEST),
                "title": title,
                "caption": f"mid = ({hi} + {lo}) // 2 = {mid};  arr[{mid}] = {v} ? {x}",
                "array_args": win(lo, hi, mid, None, None),
            })
            # 2) гілка спрацювала
            if kind == "found":
                steps.append({
                    "kind": "found",
                    "event": event,
                    "hl": dict(_HL_FOUND),
                    "title": title,
                    "caption": t("arr[mid] = {v} = {x} → знайдено, повертаємо {m}").format(
                        v=v, x=x, m=mid),
                    "array_args": win(lo, hi, mid, mid, None),
                })
            elif event["compare"] == "lt":
                steps.append({
                    "kind": "right",
                    "event": event,
                    "hl": dict(_HL_RIGHT),
                    "title": title,
                    "caption": t("arr[mid] = {v} < {x} → low = mid+1 (відкидаємо ліву половину)").format(
                        v=v, x=x),
                    "array_args": win(lo, hi, mid, None, "left"),
                })
            else:
                steps.append({
                    "kind": "left",
                    "event": event,
                    "hl": dict(_HL_LEFT),
                    "title": title,
                    "caption": t("arr[mid] = {v} > {x} → high = mid-1 (відкидаємо праву половину)").format(
                        v=v, x=x),
                    "array_args": win(lo, hi, mid, None, "right"),
                })
        elif kind == "not_found":
            steps.append({
                "kind": "notfound",
                "event": event,
                "hl": dict(_HL_NOTFOUND),
                "title": t("Вікно порожнє: low={lo} > high={hi}").format(
                    lo=event["low"], hi=event["high"]),
                "caption": t("діапазон порожній → повертаємо -1"),
                "array_args": win(int(event["low"]), int(event["high"]), None, None, None),
            })

    last = events[-1]
    r = int(last["result"])
    if r >= 0:
        steps.append({
            "kind": "final",
            "event": last,
            "hl": dict(_HL_FINAL_FOUND),
            "title": t("Готово"),
            "caption": t("знайдено {x} на індексі {i} за {c} кроків").format(
                x=x, i=r, c=last["steps"]),
            "array_args": win(r, r, None, r, None),
        })
    else:
        steps.append({
            "kind": "final",
            "event": last,
            "hl": dict(_HL_FINAL_MISS),
            "title": t("Готово"),
            "caption": t("{x} немає в масиві: -1 за {c} кроків").format(
                x=x, c=last["steps"]),
            "array_args": win(0, n - 1, None, None, None),
        })
    return steps


def pick_illustrative(steps: List[Dict]) -> List[Dict]:
    """Зріз журналу для СТАТИЧНОЇ сітки: лише розв'язки, без кадрів «перевірка».

    Кадри ``test`` («інтрига» перед розв'язком) важливі в анімації, але в
    статичній сітці вони подвоювали б кожен рядок. Лишаємо ``init``, усі
    ``right``/``left``/``found``, ``notfound`` та ``final`` — видно і відкинуті
    половини, і збіг.
    """
    return [s for s in steps if s["kind"] != "test"]


# ---------------------------------------------------------------------------
# Блок 2 — кодова панель (ліворуч)
# ---------------------------------------------------------------------------
def draw_code_panel(ax, highlights: Dict[int, str], code: Sequence[str] = CODE,
                    *, fontsize: float = 11.5) -> None:
    """Малює ``code`` на осі ``ax`` і підсвічує рядки за мапою ``highlights``.

    :param highlights: ``{індекс_рядка: колір_заливки}`` зі знімка журналу.
    Рендер **чистий**: та сама мапа → та сама картинка, без знання про алгоритм.
    """
    from matplotlib.patches import Rectangle

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    nlines = len(code)
    line_h = 1.0 / nlines
    for i, line in enumerate(code):
        y = 1.0 - (i + 0.5) * line_h
        if i in highlights:
            ax.add_patch(Rectangle((0, y - line_h * 0.46), 1, line_h * 0.92,
                                   facecolor=highlights[i], edgecolor="none", zorder=0))
        ax.text(0.03, y, line, family="monospace", fontsize=fontsize,
                va="center", ha="left", color=TEXT_DARK, zorder=2)


def code_legend_handles() -> List[Patch]:
    """Хендли легенди підсвічування коду (для ``fig.legend``)."""
    return [
        Patch(facecolor=HL_ACTIVE, edgecolor="none", label=t("активний рядок")),
        Patch(facecolor=HL_DISCARD, edgecolor="none", label=t("відкидаємо половину")),
        Patch(facecolor=HL_FOUND, edgecolor="none", label=t("збіг → return mid")),
        Patch(facecolor=HL_MISS, edgecolor="none", label=t("порожньо → return -1")),
    ]


def _caption_color(kind: str) -> str:
    """Колір підпису-вердикту за типом кроку."""
    if kind == "found":
        return GREEN_TXT
    if kind == "notfound":
        return MISS_COLOR
    if kind in ("right", "left"):
        return WINDOW
    return TEXT_FORMULA


# ---------------------------------------------------------------------------
# Композитор — одна фігура на крок (анімація) + повна сітка (статика)
# ---------------------------------------------------------------------------
def render_code_step(
    step: Dict,
    *,
    label: Optional[Label] = None,
    figsize=(11.5, 3.6),
    code: Sequence[str] = CODE,
):
    """Один крок → одна фігура ``[код | масив]`` (кадр для анімації).

    :returns: об'єкт ``Figure``.
    """
    fig, (axc, axa) = plt.subplots(
        1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1.05, 1.0]})
    draw_code_panel(axc, step["hl"], code)
    draw_window_cells(axa, label=label, value_fs=12.5, **step["array_args"])
    axa.set_title(step["title"], fontsize=11.5)
    color = _caption_color(_final_kind(step))
    if step.get("caption"):
        fig.text(0.5, 0.04, step["caption"], ha="center", va="bottom",
                 fontsize=10.5, family="monospace", color=color)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.16, wspace=0.06)
    return fig


def _final_kind(step: Dict) -> str:
    """Тип кроку для вибору кольору вердикту (final розрізняємо за found)."""
    kind = step["kind"]
    if kind == "final":
        return "found" if step["array_args"].get("found") is not None else "notfound"
    return kind


def draw_code_walkthrough_grid(
    steps: List[Dict],
    suptitle: str,
    *,
    label: Optional[Label] = None,
    code: Sequence[str] = CODE,
    row_h: float = 3.0,
    width: float = 11.5,
    legend: bool = True,
):
    """Усі ``steps`` в ОДНІЙ високій сітці: рядок = ``[код | масив]``.

    :param steps: журнал (повний або зріз :func:`pick_illustrative`).
    :returns: об'єкт ``Figure``.
    """
    nrow = len(steps)
    fig, axes = plt.subplots(nrow, 2, figsize=(width, row_h * nrow),
                             gridspec_kw={"width_ratios": [1.05, 1.0]})
    if nrow == 1:
        axes = [axes]
    for r, step in enumerate(steps):
        axc, axa = axes[r]
        draw_code_panel(axc, step["hl"], code)
        draw_window_cells(axa, label=label, value_fs=12.0, show_badge=False,
                          **step["array_args"])
        axa.set_title(step["title"], fontsize=11)
        if step.get("caption"):
            axa.text(0.5, -0.14, step["caption"], transform=axa.transAxes,
                     ha="center", va="top", fontsize=9.5, family="monospace",
                     color=_caption_color(_final_kind(step)), clip_on=False)

    fig.suptitle(suptitle, fontsize=14, fontweight="bold")
    if legend:
        fig.legend(handles=code_legend_handles(), loc="lower center", ncol=4,
                   frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.004))
    bottom = 0.03 if legend else 0.01
    fig.tight_layout(rect=(0, bottom, 1, 0.985), h_pad=3.2)
    return fig
