"""Візуалізації для навчального розбору двійкового (бінарного) пошуку.

Двійковий пошук **не змінює** масив — він лише звужує діапазон ``[low..high]``,
у якому ще може бути значення. Тому центральний образ розбору — **нерухомий ряд
відсортованих комірок** і **вікно, що халвиться**: активні комірки діапазону
підсвічені (блакитні), уже відкинуті половини — приглушені, проба ``mid`` —
рожева, а знайдений збіг — зелений. Покажчики ``low``/``high``/``mid`` підписані,
угорі — бейдж «шукаємо: x». Усі складніші кадри збираються з однієї базової
функції :func:`draw_window_cells`:

* :func:`draw_search_window` — сигнатурний кадр: відсортований масив із вікном
  ``[low..high]``, покажчиками й бейджем (нейтральний або в стані одного кроку);
* :func:`draw_window_cells` — ряд комірок у стані одного кроку (малює на осі);
* :func:`draw_binary_step` — головний кадр кроку: порівняння ``arr[mid]`` з ``x``
  і яка половина відкидається;
* :func:`draw_window_evolution` — усі кроки одне під одним (вікно халвиться щоразу);
* :func:`steps_table` — текстова таблиця кроків ``low/high/mid/arr[mid]/x/знайдено?``;
* :func:`draw_cases` — порівняння випадків (найкращий / гірший / відсутній);
* :func:`draw_log_explainer` — пояснення логарифма: скільки халвінгів ``n → 1``;
* :func:`draw_linear_vs_binary` — графік ``n`` проти ``log₂ n`` (відтворення конспекту);
* :func:`draw_intuition` — інтуїція: вгадування числа поділом навпіл;
* :func:`step_summary` / :func:`show_step` — текстовий підсумок кроку + кадр.

Кольорова мова (єдина для всіх візуалізацій, див. :mod:`binary_search.style`):

* 🟦 блакитний — активне вікно ``[low..high]`` (тут ще може бути ``x``);
* 🩶 приглушений — уже відкинуті половини (поза вікном);
* 🟥 світло-червоний (✗) — половина, яку відкидаємо саме зараз;
* 🌸 рожевий — ``mid``, поточна проба;
* 🟢 зелений — знайдений збіг.
"""

from __future__ import annotations

from typing import Callable, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

from .core import Event
from .i18n import t
from .style import (
    BADGE_EDGE,
    BADGE_FILL,
    BADGE_TXT,
    CELL_CUT,
    CELL_CUT_EDGE,
    CELL_DISCARDED,
    CELL_DISCARDED_EDGE,
    CELL_DISCARDED_TXT,
    CELL_FOUND,
    CELL_FOUND_EDGE,
    CELL_MID,
    CELL_MID_EDGE,
    CELL_TEXT,
    CELL_WINDOW,
    CELL_WINDOW_EDGE,
    CURVE_BINARY,
    CURVE_LINEAR,
    FIGURE_DPI,
    GREEN_TXT,
    HEADER_TXT,
    MISS_COLOR,
    MUTED_TXT,
    PINK,
    SUBLABEL_TXT,
    TEXT_DARK,
    TEXT_FORMULA,
    WINDOW,
    configure_style,
)

# :func:`configure_style` лишається доступною з цього модуля задля зручності
# (приклади імпортують її саме звідси), але визначена в :mod:`binary_search.style`.

__all__ = [
    "configure_style",
    "format_value",
    "array_str",
    "draw_window_cells",
    "draw_search_window",
    "draw_binary_step",
    "draw_window_evolution",
    "steps_table",
    "draw_cases",
    "draw_log_explainer",
    "draw_linear_vs_binary",
    "draw_intuition",
    "step_title",
    "step_caption",
    "step_summary",
    "show_step",
    "print_result",
]

Label = Callable[[object], str]


# ---------------------------------------------------------------------------
# Допоміжні форматувальники
# ---------------------------------------------------------------------------
def format_value(v: object) -> str:
    """Форматує значення без зайвих нулів (``7`` замість ``7.0``)."""
    if isinstance(v, float) and v.is_integer():
        return f"{int(v)}"
    if isinstance(v, (int, float)):
        return f"{v:g}"
    return str(v)


def _label(label: Optional[Label]) -> Label:
    return label if label is not None else format_value


def array_str(array: Sequence, label: Optional[Label] = None) -> str:
    """Масив одним рядком: ``[1, 3, 5, 8, 10]`` (через підписи елементів)."""
    lab = _label(label)
    return "[" + ", ".join(lab(x) for x in array) + "]"


# ---------------------------------------------------------------------------
# Базова панель: ряд комірок із вікном [low..high] (малює на переданій осі)
# ---------------------------------------------------------------------------
#: Геометрія однієї комірки (у даних-координатах осі).
_CW, _CH = 0.90, 0.90


def _cut_range(low: int, high: int, mid: int, discard: Optional[str]):
    """Діапазон комірок, що відкидаються ЗАРАЗ (без mid — він рожевий)."""
    if discard == "left":
        return low, mid - 1            # arr[mid] < x → ліва половина геть
    if discard == "right":
        return mid + 1, high           # arr[mid] > x → права половина геть
    return None


def draw_window_cells(
    ax,
    array: Sequence,
    *,
    target: object = None,
    low: Optional[int] = None,
    high: Optional[int] = None,
    mid: Optional[int] = None,
    found: Optional[int] = None,
    discard: Optional[str] = None,
    label: Optional[Label] = None,
    show_index: bool = True,
    show_pointers: bool = True,
    show_badge: bool = True,
    value_fs: float = 13.0,
    index_fs: float = 9.5,
) -> None:
    """Малює нерухомий ряд комірок у стані одного кроку пошуку на осі ``ax``.

    :param target: шукане значення для бейджа «шукаємо: x» (``None`` — без бейджа).
    :param low, high: межі активного вікна ``[low..high]`` (комірки поза ним —
        приглушені, уже відкинуті половини).
    :param mid: індекс проби (рожева комірка + покажчик ▼).
    :param found: індекс знайденого збігу (зелена комірка); ``None`` — не знайдено.
    :param discard: ``"left"`` / ``"right"`` — яку половину відкидаємо саме зараз
        (світло-червоні комірки з ✗); ``None`` — нічого не відкидаємо на цьому кадрі.
    """
    lab = _label(label)
    n = len(array)
    has_window = low is not None and high is not None
    cut = _cut_range(low, high, mid, discard) if (has_window and mid is not None) else None

    def in_cut(i: int) -> bool:
        return cut is not None and cut[0] <= i <= cut[1]

    for i, v in enumerate(array):
        if found is not None and i == found:
            fill, edge, txt, lw = CELL_FOUND, CELL_FOUND_EDGE, CELL_TEXT, 2.6
            mark, mark_c = "✓", CELL_FOUND_EDGE
        elif mid is not None and i == mid:
            fill, edge, txt, lw = CELL_MID, CELL_MID_EDGE, CELL_TEXT, 2.6
            mark, mark_c = None, None
        elif in_cut(i):
            fill, edge, txt, lw = CELL_CUT, CELL_CUT_EDGE, CELL_DISCARDED_TXT, 1.5
            mark, mark_c = "✗", MISS_COLOR
        elif has_window and low <= i <= high:
            fill, edge, txt, lw = CELL_WINDOW, CELL_WINDOW_EDGE, CELL_TEXT, 1.8
            mark, mark_c = None, None
        else:
            fill, edge, txt, lw = CELL_DISCARDED, CELL_DISCARDED_EDGE, CELL_DISCARDED_TXT, 1.2
            mark, mark_c = None, None

        ax.add_patch(FancyBboxPatch(
            (i - _CW / 2, -_CH / 2), _CW, _CH,
            boxstyle="round,pad=0,rounding_size=0.10",
            facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2,
            mutation_aspect=1.0))
        ax.text(i, 0, lab(v), ha="center", va="center", fontsize=value_fs,
                color=txt, fontweight="bold", zorder=3)
        if mark:
            ax.text(i + _CW / 2 - 0.08, _CH / 2 - 0.06, mark, ha="right", va="top",
                    fontsize=index_fs + 1.0, color=mark_c, fontweight="bold", zorder=4)

        if show_index:
            ax.text(i, -_CH / 2 - 0.22, str(i), ha="center", va="top",
                    fontsize=index_fs, color=MUTED_TXT, zorder=3)

    # покажчик ▼ mid над поточною / знайденою коміркою
    if show_pointers and found is not None:
        ax.text(found, _CH / 2 + 0.26, "▼", ha="center", va="center",
                fontsize=15, color=CELL_FOUND_EDGE, fontweight="bold", zorder=4)
        ax.text(found, _CH / 2 + 0.60, "mid", ha="center", va="center",
                fontsize=9.5, color=CELL_FOUND_EDGE, fontweight="bold", zorder=4)
    elif show_pointers and mid is not None:
        ax.text(mid, _CH / 2 + 0.26, "▼", ha="center", va="center",
                fontsize=15, color=PINK, fontweight="bold", zorder=4)
        ax.text(mid, _CH / 2 + 0.60, "mid", ha="center", va="center",
                fontsize=9.5, color=PINK, fontweight="bold", zorder=4)

    # дужка активного вікна [low..high] + покажчики low/high під рядом комірок
    yb = -_CH / 2 - 0.50
    if show_pointers and has_window and low <= high:
        ax.plot([low - _CW / 2 + 0.06, high + _CW / 2 - 0.06], [yb, yb],
                color=WINDOW, lw=2.0, zorder=3, solid_capstyle="round")
        for xb in (low - _CW / 2 + 0.06, high + _CW / 2 - 0.06):
            ax.plot([xb, xb], [yb - 0.07, yb + 0.07], color=WINDOW, lw=2.0, zorder=3)
        if low == high:
            ax.text(low, yb - 0.20, "low = high", ha="center", va="top",
                    fontsize=9.5, color=WINDOW, fontweight="bold", zorder=4)
        else:
            ax.text(low, yb - 0.20, "low", ha="center", va="top",
                    fontsize=9.5, color=WINDOW, fontweight="bold", zorder=4)
            ax.text(high, yb - 0.20, "high", ha="center", va="top",
                    fontsize=9.5, color=WINDOW, fontweight="bold", zorder=4)
    elif show_pointers and has_window and low > high:
        # порожнє вікно (low > high) — діапазону немає
        xm = (low + high) / 2.0
        ax.text(xm, yb - 0.04, t("вікно порожнє (low > high)"), ha="center", va="top",
                fontsize=10, color=MISS_COLOR, fontweight="bold", zorder=4)

    # бейдж «шукаємо: x» — угорі ліворуч
    if show_badge and target is not None:
        ax.text(-0.46, _CH / 2 + 1.02, t("шукаємо: {x}").format(x=format_value(target)),
                ha="left", va="center", fontsize=11.5, color=BADGE_TXT,
                fontweight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.34", facecolor=BADGE_FILL,
                          edgecolor=BADGE_EDGE, linewidth=1.4))

    ax.set_xlim(-0.7, n - 0.3)
    top = _CH / 2 + (1.42 if (show_badge and target is not None) else 0.92)
    bottom = yb - (0.50 if show_pointers else 0.0) - (0.28 if show_index else 0.0)
    ax.set_ylim(bottom, top)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)


def draw_search_window(
    array: Sequence,
    *,
    target: object = None,
    low: Optional[int] = None,
    high: Optional[int] = None,
    mid: Optional[int] = None,
    found: Optional[int] = None,
    discard: Optional[str] = None,
    label: Optional[Label] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (8.0, 2.9),
):
    """Сигнатурний кадр: відсортований масив із вікном ``[low..high]``.

    Якщо ``low``/``high`` не задано — показує весь масив як активне вікно
    (нейтральний стан, ще до першого кроку). Це «обкладинка» розбору.

    :returns: об'єкт ``Figure``.
    """
    if low is None and high is None and found is None:
        low, high = 0, len(array) - 1
    fig, ax = plt.subplots(figsize=figsize)
    draw_window_cells(ax, array, target=target, low=low, high=high, mid=mid,
                      found=found, discard=discard, label=label)
    if title is None:
        title = t("Відсортований масив — усе вікно [low..high] активне")
    ax.set_title(title, fontsize=13)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Текстові заголовки/підписи кроку
# ---------------------------------------------------------------------------
def step_title(event: Event) -> str:
    """Типовий заголовок кадру для події журналу."""
    kind = event["kind"]
    x = format_value(event["target"])
    if kind == "init":
        return t("Старт: вікно [0..{h}], шукаємо {x}").format(
            h=event["high"], x=x)
    if kind in ("probe", "found"):
        return t("Крок {k}: low={lo}, high={hi}, mid={m}").format(
            k=event["steps"], lo=event["low"], hi=event["high"], m=event["mid"])
    if kind == "not_found":
        return t("Вікно порожнє: low={lo} > high={hi}").format(
            lo=event["low"], hi=event["high"])
    # final
    if int(event["result"]) >= 0:
        return t("Готово: знайдено на індексі {i}").format(i=event["result"])
    return t("Готово: елемента немає (-1)")


def step_caption(event: Event) -> str:
    """Підпис-вердикт під кадром (що сталося на цьому кроці)."""
    kind = event["kind"]
    x = format_value(event["target"])
    if kind == "probe":
        v = format_value(event["value"])
        if event["compare"] == "lt":
            return t("arr[mid] = {v} < {x} → x праворуч, відкидаємо ліву половину (low = mid+1)").format(v=v, x=x)
        return t("arr[mid] = {v} > {x} → x ліворуч, відкидаємо праву половину (high = mid-1)").format(v=v, x=x)
    if kind == "found":
        v = format_value(event["value"])
        return t("arr[mid] = {v} = {x} → збіг! повертаємо {i}").format(
            v=v, x=x, i=event["mid"])
    if kind == "not_found":
        return t("діапазон порожній → {x} немає, повертаємо -1").format(x=x)
    return ""


def _counters(event: Event) -> str:
    return t("кроків: {c}").format(c=event["steps"])


def _state_args(event: Event) -> dict:
    """Аргументи стану (low/high/mid/found/discard) із події журналу."""
    kind = event["kind"]
    if kind == "probe":
        discard = "left" if event["compare"] == "lt" else "right"
        return dict(low=int(event["low"]), high=int(event["high"]),
                    mid=int(event["mid"]), found=None, discard=discard)
    if kind == "found":
        return dict(low=int(event["low"]), high=int(event["high"]),
                    mid=int(event["mid"]), found=int(event["mid"]), discard=None)
    if kind == "not_found":
        return dict(low=int(event["low"]), high=int(event["high"]),
                    mid=None, found=None, discard=None)
    if kind == "final":
        r = int(event["result"])
        if r >= 0:
            return dict(low=r, high=r, mid=None, found=r, discard=None)
        n = len(event["array"])
        return dict(low=0, high=n - 1, mid=None, found=None, discard=None)
    # init
    return dict(low=int(event["low"]), high=int(event["high"]),
                mid=None, found=None, discard=None)


# ---------------------------------------------------------------------------
# Головний кадр кроку: вікно + проба + відкидання половини + вердикт
# ---------------------------------------------------------------------------
def draw_binary_step(
    event: Event,
    *,
    label: Optional[Label] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (8.0, 3.6),
):
    """Головний кадр одного кроку: ряд комірок, проба ``mid``, вердикт і лічильник.

    :param event: подія журналу :func:`binary_search.core.binary_search_steps`.
    :returns: об'єкт ``Figure``.
    """
    fig, ax = plt.subplots(figsize=figsize)
    draw_window_cells(ax, event["array"], target=event["target"], label=label,
                      **_state_args(event))
    ax.set_title(step_title(event) if title is None else title, fontsize=13)

    caption = step_caption(event)
    if event["kind"] == "found" or (event["kind"] == "final" and int(event["result"]) >= 0):
        color = GREEN_TXT
    elif event["kind"] == "not_found" or (event["kind"] == "final" and int(event["result"]) < 0):
        color = MISS_COLOR
    else:
        color = TEXT_FORMULA
    if caption:
        ax.text(0.5, -0.02, caption, transform=ax.transAxes, ha="center", va="top",
                fontsize=11.0, color=color, fontweight="bold")
    ax.text(0.5, -0.14, _counters(event), transform=ax.transAxes, ha="center",
            va="top", fontsize=10, color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    return fig


# ---------------------------------------------------------------------------
# Зведена «драбинка»: усі кроки одне під одним — вікно халвиться щоразу
# ---------------------------------------------------------------------------
def _mini_cell(ax, x, y, w, h, text, fill, edge, txt, lw, fs, mark=None,
               mark_color=None):
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0,rounding_size=0.08",
        facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=txt,
            fontweight="bold", zorder=3)
    if mark:
        ax.text(x + w / 2 - 0.07, y + h / 2 - 0.05, mark, ha="right", va="top",
                fontsize=fs - 2, color=mark_color, fontweight="bold", zorder=4)


def draw_window_evolution(
    events: List[Event],
    suptitle: Optional[str] = None,
    *,
    label: Optional[Label] = None,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Зведена «драбинка»: рядок на кожен крок, вікно ``[low..high]`` халвиться.

    Кожен рядок — стан масиву на одному кроці: блакитні комірки = активне вікно,
    рожева = ``mid``, приглушені = вже відкинуті половини, зелена (✓) = знайдена.
    Видно, як вікно щоразу звужується вдвічі.

    :param events: журнал :func:`binary_search.core.binary_search_steps`.
    :returns: об'єкт ``Figure``.
    """
    lab = _label(label)
    rows = [e for e in events if e["kind"] in ("probe", "found", "not_found")]
    arr = events[0]["array"]
    n = len(arr)
    nrows = len(rows)
    last = events[-1]

    if figsize is None:
        figsize = (max(6.4, n * 0.92 + 3.0), nrows * 0.78 + 1.6)
    fig, ax = plt.subplots(figsize=figsize)
    w = h = 0.84

    # шапка зі стовпчиком індексів
    for j in range(n):
        ax.text(j, nrows + 0.05, str(j), ha="center", va="bottom",
                fontsize=9, color=MUTED_TXT)
    ax.text(-1.5, nrows + 0.05, t("індекс"), ha="right", va="bottom",
            fontsize=9, color=HEADER_TXT)

    for r, ev in enumerate(rows):
        y = nrows - 1 - r
        st = _state_args(ev)
        lo, hi, mid, fnd = st["low"], st["high"], st["mid"], st["found"]
        discard = st["discard"]
        cut = _cut_range(lo, hi, mid, discard) if mid is not None else None
        for j in range(n):
            if fnd is not None and j == fnd:
                fill, edge, txt, lw, mark, mc = (
                    CELL_FOUND, CELL_FOUND_EDGE, CELL_TEXT, 2.2, "✓", CELL_FOUND_EDGE)
            elif mid is not None and j == mid:
                fill, edge, txt, lw, mark, mc = (
                    CELL_MID, CELL_MID_EDGE, CELL_TEXT, 2.2, None, None)
            elif cut is not None and cut[0] <= j <= cut[1]:
                fill, edge, txt, lw, mark, mc = (
                    CELL_CUT, CELL_CUT_EDGE, CELL_DISCARDED_TXT, 1.2, "✗", MISS_COLOR)
            elif lo <= j <= hi:
                fill, edge, txt, lw, mark, mc = (
                    CELL_WINDOW, CELL_WINDOW_EDGE, CELL_TEXT, 1.6, None, None)
            else:
                fill, edge, txt, lw, mark, mc = (
                    CELL_DISCARDED, CELL_DISCARDED_EDGE, CELL_DISCARDED_TXT, 1.1, None, None)
            _mini_cell(ax, j, y, w, h, lab(arr[j]), fill, edge, txt, lw, 11,
                       mark=mark, mark_color=mc)

        # лівий підпис рядка
        if ev["kind"] == "found":
            left = t("збіг!")
            lc = GREEN_TXT
        elif ev["kind"] == "not_found":
            left = t("-1")
            lc = MISS_COLOR
        else:
            left = t("крок {k}").format(k=ev["steps"])
            lc = PINK
        ax.text(-1.5, y, left, ha="right", va="center", fontsize=10,
                color=lc, fontweight="bold")

    ax.text((n - 1) / 2.0, -1.15,
            t("разом: {c} кроків").format(c=last["steps"]),
            ha="center", va="top", fontsize=10.5, color=TEXT_FORMULA,
            fontweight="bold")

    if suptitle is None:
        suptitle = t("Вікно [low..high] звужується вдвічі щокроку")
    ax.set_title(suptitle, fontsize=13)
    ax.set_xlim(-3.4, n - 0.3)
    ax.set_ylim(-1.6, nrows + 0.7)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Таблиця кроків: low / high / mid / arr[mid] / x / знайдено?
# ---------------------------------------------------------------------------
def steps_table(events: List[Event], *, label: Optional[Label] = None) -> str:
    """Текстова таблиця кроків ``low/high/mid/arr[mid]/x/знайдено?`` (як у конспекті).

    Будується з журналу :func:`binary_search.core.binary_search_steps`, тож числа
    гарантовано збігаються з покроковими кадрами. Усі індекси — **абсолютні** (у
    вихідному масиві), тому останній ``mid`` для знайденого — це і є відповідь.
    """
    lab = _label(label)
    rows = [e for e in events if e["kind"] in ("probe", "found", "not_found")]
    x = format_value(events[0]["target"])
    headers = [t("крок"), "low", "high", "mid", "arr[mid]", "x", t("знайдено?")]
    data: List[List[str]] = []
    for k, e in enumerate(rows, 1):
        if e["kind"] == "not_found":
            data.append([str(k), str(e["low"]), str(e["high"]), "—", "—", x, t("ні")])
        else:
            found = t("так") if e["kind"] == "found" else t("ні")
            data.append([str(k), str(e["low"]), str(e["high"]), str(e["mid"]),
                         lab(e["value"]), x, found])

    widths = [len(h) for h in headers]
    for row in data:
        for c, cell in enumerate(row):
            widths[c] = max(widths[c], len(cell))

    def fmt(row: Sequence[str]) -> str:
        return " | ".join(cell.rjust(widths[c]) for c, cell in enumerate(row))

    sep = "-+-".join("-" * w for w in widths)
    lines = [fmt(headers), sep]
    lines.extend(fmt(row) for row in data)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Порівняння випадків: найкращий / гірший / відсутній
# ---------------------------------------------------------------------------
def draw_cases(
    cases: List[dict],
    *,
    label: Optional[Label] = None,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Порівняння випадків: для кожного — фінальний стан масиву + кількість кроків.

    :param cases: список словників ``{"array", "target", "label", "result",
        "steps"}`` (``result`` — знайдений індекс або ``-1``).
    :returns: об'єкт ``Figure``.
    """
    nrows = len(cases)
    n = max(len(c["array"]) for c in cases)
    if figsize is None:
        figsize = (max(7.8, n * 0.92 + 3.6), nrows * 1.5 + 0.9)
    fig, axes = plt.subplots(nrows, 1, figsize=figsize)
    if nrows == 1:
        axes = [axes]

    for ax, case in zip(axes, cases):
        arr = case["array"]
        r = int(case["result"])
        if r >= 0:
            st = dict(low=r, high=r, found=r)
        else:
            st = dict(low=0, high=len(arr) - 1, found=None)
        draw_window_cells(ax, arr, target=case["target"], label=label,
                          show_pointers=False, show_badge=False, show_index=True,
                          value_fs=12.0, index_fs=8.5, **st)
        ax.set_title(case["label"], fontsize=11.5, loc="left", color=HEADER_TXT)
        col = GREEN_TXT if r >= 0 else MISS_COLOR
        ax.text(len(arr) - 0.35, 0,
                t("{c} кроків").format(c=case["steps"]),
                ha="left", va="center", fontsize=12.5, color=col, fontweight="bold")
        ax.set_xlim(-0.7, len(arr) + 2.1)

    fig.suptitle(t("Аналіз випадків: скільки кроків до результату?"), fontsize=13.5)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.2)
    return fig


# ---------------------------------------------------------------------------
# Пояснення логарифма: скільки халвінгів n → n/2 → … → 1
# ---------------------------------------------------------------------------
def draw_log_explainer(
    n: int = 16,
    *,
    figsize: Tuple[float, float] = (8.6, 3.4),
):
    """Пояснення логарифма: скільки разів поділити ``n`` навпіл до ``1``.

    Малює послідовність ``n → n/2 → n/4 → … → 1`` зі стрілками «÷2» між блоками.
    Кількість поділів і є :math:`\\lceil\\log_2 n\\rceil` — стільки кроків у
    гіршому випадку робить двійковий пошук.

    :returns: об'єкт ``Figure``.
    """
    sizes = [n]
    while sizes[-1] > 1:
        sizes.append((sizes[-1] + 1) // 2)
    halvings = len(sizes) - 1

    fig, ax = plt.subplots(figsize=figsize)
    bw, gap = 1.0, 0.62
    for i, s in enumerate(sizes):
        x = i * (bw + gap)
        ax.add_patch(FancyBboxPatch(
            (x, -0.42), bw, 0.84,
            boxstyle="round,pad=0,rounding_size=0.12",
            facecolor=CELL_WINDOW, edgecolor=CELL_WINDOW_EDGE, linewidth=1.8, zorder=2))
        ax.text(x + bw / 2, 0, str(s), ha="center", va="center", fontsize=14,
                color=CELL_TEXT, fontweight="bold", zorder=3)
        if i < len(sizes) - 1:
            ax.annotate("", xy=(x + bw + gap, 0), xytext=(x + bw, 0),
                        arrowprops=dict(arrowstyle="-|>", color=PINK, lw=2.0), zorder=3)
            ax.text(x + bw + gap / 2, 0.30, "÷2", ha="center", va="bottom",
                    fontsize=10.5, color=PINK, fontweight="bold", zorder=4)

    total_w = len(sizes) * (bw + gap) - gap
    ax.text(total_w / 2 - gap / 2, -0.92,
            t("{h} поділів навпіл: log₂ {n} ≈ {h}  →  стільки кроків у гіршому випадку").format(
                h=halvings, n=n),
            ha="center", va="top", fontsize=11.5, color=TEXT_FORMULA, fontweight="bold")

    ax.set_title(t("Логарифм: скільки разів поділити n навпіл до 1?"), fontsize=13)
    ax.set_xlim(-0.4, total_w + 0.2)
    ax.set_ylim(-1.5, 0.8)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Графік: лінійний O(n) проти двійкового O(log n) — відтворення конспекту
# ---------------------------------------------------------------------------
def draw_linear_vs_binary(
    n_max: int = 20,
    *,
    figsize: Tuple[float, float] = (8.4, 5.2),
):
    """Графік ``n`` проти ``log₂ n`` — відтворення фігури з конспекту.

    Лінійний пошук (``≈ n`` кроків) — **синя** пряма; двійковий (``≈ log₂ n``) —
    **зелена**, майже плоска крива. Видно ключову перевагу: подвоєння ``n`` додає
    лінійному пошуку вдвічі більше кроків, а двійковому — лише один.

    :returns: об'єкт ``Figure``.
    """
    n = np.arange(1, n_max + 1, dtype=float)
    linear = n
    binary = np.log2(n)

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(n, linear, color=CURVE_LINEAR, linewidth=2.6, label=t("лінійний пошук"))
    ax.plot(n, binary, color=CURVE_BINARY, linewidth=2.6, label=t("двійковий пошук"))

    ax.set_title(t("Порівняння лінійного та двійкового пошуку"), fontsize=13)
    ax.set_xlabel(t("кількість елементів (n)"), fontsize=11, color=HEADER_TXT)
    ax.set_ylabel(t("кількість кроків"), fontsize=11, color=HEADER_TXT)
    ax.legend(loc="upper left", fontsize=11, frameon=True, framealpha=0.92)
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.margins(x=0.01)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Інтуїція: вгадування числа поділом навпіл
# ---------------------------------------------------------------------------
def draw_intuition(
    secret: int = 73,
    hi: int = 100,
    *,
    figsize: Tuple[float, float] = (8.6, 3.8),
):
    """Ілюстрація для розділу «Інтуїція»: вгадування числа ``1..hi`` поділом навпіл.

    Кожен рядок — інтервал-кандидат; ми називаємо його **середину**, дізнаємось
    «більше/менше» й відкидаємо половину. За кілька кроків інтервал стискається до
    одного числа — так само, як вікно ``[low..high]`` у двійковому пошуку.

    :returns: об'єкт ``Figure``.
    """
    # розіграємо двійковий пошук на діапазоні 1..hi (значення = індекс+1)
    low, high = 1, hi
    rows = []  # (low, high, mid, direction)
    while low <= high:
        mid = (low + high) // 2
        if mid < secret:
            rows.append((low, high, mid, "right"))
            low = mid + 1
        elif mid > secret:
            rows.append((low, high, mid, "left"))
            high = mid - 1
        else:
            rows.append((low, high, mid, "found"))
            break

    nrows = len(rows)
    fig, ax = plt.subplots(figsize=figsize)
    span = hi  # координати 1..hi
    for r, (lo, h, mid, direction) in enumerate(rows):
        y = nrows - 1 - r
        # повна шкала (приглушена)
        ax.add_patch(FancyBboxPatch(
            (0.5, y - 0.30), span, 0.60, boxstyle="round,pad=0,rounding_size=0.05",
            facecolor=CELL_DISCARDED, edgecolor=CELL_DISCARDED_EDGE, linewidth=1.0, zorder=1))
        # активний інтервал [lo..h]
        ax.add_patch(FancyBboxPatch(
            (lo - 0.5, y - 0.30), (h - lo + 1), 0.60,
            boxstyle="round,pad=0,rounding_size=0.05",
            facecolor=CELL_WINDOW, edgecolor=CELL_WINDOW_EDGE, linewidth=1.6, zorder=2))
        # проба mid
        mc = CELL_FOUND_EDGE if direction == "found" else PINK
        ax.plot([mid, mid], [y - 0.34, y + 0.34], color=mc, lw=2.4, zorder=3)
        ax.text(mid, y + 0.42, str(mid), ha="center", va="bottom", fontsize=9.5,
                color=mc, fontweight="bold", zorder=4)
        # підпис рішення
        if direction == "found":
            cap = t("вгадали: {m}!").format(m=mid)
            cc = GREEN_TXT
        elif direction == "right":
            cap = t("{m} < {s} → більше").format(m=mid, s=secret)
            cc = PINK
        else:
            cap = t("{m} > {s} → менше").format(m=mid, s=secret)
            cc = PINK
        ax.text(span + 2.0, y, cap, ha="left", va="center", fontsize=10,
                color=cc, fontweight="bold", zorder=4)

    ax.text(0.5 + span / 2.0, -0.95,
            t("{k} кроків замість {n} — щоразу відкидаємо половину").format(k=nrows, n=hi),
            ha="center", va="top", fontsize=11, color=TEXT_FORMULA, fontweight="bold")
    ax.set_title(t("Вгадай число 1–{hi}: називай середину й відкидай половину").format(hi=hi),
                 fontsize=13)
    ax.set_xlim(-2, span + 22)
    ax.set_ylim(-1.4, nrows + 0.4)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Текстовий підсумок кроку + кадр
# ---------------------------------------------------------------------------
def step_summary(event: Event, *, label: Optional[Label] = None) -> str:
    """Повертає текстовий підсумок однієї події журналу (що сталося і чому)."""
    title = step_title(event)
    caption = step_caption(event)
    if caption:
        return f"{title}: {caption}"
    return title


def show_step(
    event: Event,
    *,
    label: Optional[Label] = None,
    save_path: Optional[str] = None,
):
    """Друкує текстовий підсумок події та малює головний кадр кроку.

    :param save_path: якщо задано — зберігає кадр у файл.
    :returns: об'єкт ``Figure``.
    """
    print(step_summary(event, label=label))
    fig = draw_binary_step(event, label=label)
    if save_path:
        fig.savefig(save_path, bbox_inches="tight", dpi=FIGURE_DPI)
    return fig


def print_result(events: List[Event], *, label: Optional[Label] = None) -> None:
    """Друкує підсумок: масив, шукане значення та результат (формат для консолі)."""
    first, last = events[0], events[-1]
    print(t("Масив:   {arr}").format(arr=array_str(first["array"], label=label)))
    print(t("Шукаємо: {x}").format(x=format_value(first["target"])))
    print(t("Результат: індекс {r}   ·   кроків: {c}").format(
        r=last["result"], c=last["steps"]))
