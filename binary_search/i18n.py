# -*- coding: utf-8 -*-
"""Двомовні підписи для візуалізацій (uk за замовчуванням / en).

Замість важкої інфраструктури ``gettext``/``.po`` тут застосовано прийом
**«вихідний рядок — це і є ключ»**: ключем у словнику перекладів виступає сам
український рядок. Наслідки:

* **Мова за замовчуванням лишається байт-у-байт незмінною.** Коли ``LANG == "uk"``,
  :func:`t` повертає аргумент *без жодного пошуку* — український вивід (і всі
  раніше згенеровані рисунки) ідентичні тим, що були б і без i18n узагалі.
* **Відсутній переклад «деградує» безпечно** до вихідного рядка (``_EN.get(s, s)``):
  забули перекласти — отримаєте український підпис, а не ``KeyError`` чи ``"???"``.
* **Нуль інфраструктури** — один Python-файл, жодних білд-кроків.

Оркестратор (скрипти ``examples/``) перемикає мову через :func:`set_lang`
(``"en"`` із аргументів CLI) і кладе рисунки в ``docs/images/en/``. Той самий код
малювання, той самий білдер — змінюється лише глобальний ``LANG``, і всі виклики
:func:`t` всередині повертають переклад. Жодна функція-фігура не знає про мову.

Правила вживання у коді фігур:

* обгортайте **шаблон**, а не результат: ``t("…{x}…").format(x=v)``, ніколи
  ``t(f"…{v}…")`` — інакше ключ щоразу інакший і переклад не знайдеться;
* ключ у :data:`_EN` має збігатися з рядком у коді **символ-у-символ**, включно з
  пробілами, переносами ``\\n``, тире (``–`` en-dash ≠ ``-`` дефіс), стрілками
  (``→``, ``↔``) та позначками ``✓``/``✗``;
* суто символьні/числові рядки (без жодного українського слова — напр.
  ``"arr[0] == 8?"``) у словник НЕ заносимо: :func:`t` поверне їх незмінними, а
  виглядають вони однаково обома мовами.
"""

from __future__ import annotations

import re
from typing import Dict, Set

#: Мова за замовчуванням (= вихідна мова рядків-ключів у коді).
LANG = "uk"

#: Будь-яка кирилична літера — ознака «це український рядок, а не формула/символи».
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")

#: Аудит повноти перекладу: рядки з кирилицею, які в режимі ``en`` НЕ знайшлися в
#: :data:`_EN` (тобто лишилися б українськими). Наповнюється на льоту в :func:`t`;
#: має бути порожнім після повного прогону ``en`` — це й перевіряють тести/збірка.
missing_translations: Set[str] = set()


def set_lang(lang: str) -> None:
    """Встановити мову підписів: ``"uk"`` (типово) або ``"en"``."""
    global LANG
    assert lang in ("uk", "en"), lang
    LANG = lang


def get_lang() -> str:
    """Повернути поточну мову підписів (``"uk"`` або ``"en"``)."""
    return LANG


def t(s: str) -> str:
    """Повернути підпис мовою :data:`LANG` (ключ — вихідний український рядок).

    Для ``LANG == "uk"`` повертає ``s`` без змін (нульовий ризик регресій); для
    ``"en"`` — переклад із :data:`_EN`, а якщо його немає — безпечно сам ``s``.
    Якщо в режимі ``en`` рядок містить кирилицю, але перекладу немає, він
    запам'ятовується в :data:`missing_translations` (мовчазний аудит — не падаємо,
    лише фіксуємо «забутий» ключ).
    """
    if LANG == "uk":
        return s                # мова за замовчуванням: жодного пошуку, байт-у-байт
    out = _EN.get(s)
    if out is None:
        if _CYRILLIC.search(s):
            missing_translations.add(s)   # забутий/неточний ключ — фіксуємо для аудиту
        return s                # відсутній ключ -> безпечно повертаємо вихідний рядок
    return out


# ---------------------------------------------------------------------------
# Словник перекладів (uk -> en).
#
# Згруповано за місцем появи. Шаблони з {плейсхолдерами} перекладені цілком — у
# коді їх викликають як t(шаблон).format(...). НЕ перейменовуйте плейсхолдери:
# їхні імена мусять збігатися з тими, що у виклику .format().
# ---------------------------------------------------------------------------
_EN: Dict[str, str] = {
    # --- visualization: бейдж, вікно, лічильники ------------------------------
    "шукаємо: {x}": "searching for: {x}",
    "вікно порожнє (low > high)": "window empty (low > high)",
    "Відсортований масив — усе вікно [low..high] активне":
        "Sorted array — the whole window [low..high] is active",
    "кроків: {c}": "steps: {c}",
    "індекс": "index",

    # --- visualization.step_title ---------------------------------------------
    "Старт: вікно [0..{h}], шукаємо {x}": "Start: window [0..{h}], searching for {x}",
    "Крок {k}: low={lo}, high={hi}, mid={m}": "Step {k}: low={lo}, high={hi}, mid={m}",
    "Вікно порожнє: low={lo} > high={hi}": "Window empty: low={lo} > high={hi}",
    "Готово: знайдено на індексі {i}": "Done: found at index {i}",
    "Готово: елемента немає (-1)": "Done: the element is absent (-1)",

    # --- visualization.step_caption -------------------------------------------
    "arr[mid] = {v} < {x} → x праворуч, відкидаємо ліву половину (low = mid+1)":
        "arr[mid] = {v} < {x} → x is on the right, drop the left half (low = mid+1)",
    "arr[mid] = {v} > {x} → x ліворуч, відкидаємо праву половину (high = mid-1)":
        "arr[mid] = {v} > {x} → x is on the left, drop the right half (high = mid-1)",
    "arr[mid] = {v} = {x} → збіг! повертаємо {i}":
        "arr[mid] = {v} = {x} → match! return {i}",
    "діапазон порожній → {x} немає, повертаємо -1":
        "range is empty → {x} is absent, return -1",

    # --- visualization.draw_window_evolution ----------------------------------
    "збіг!": "match!",
    "-1": "-1",
    "крок {k}": "step {k}",
    "разом: {c} кроків": "total: {c} steps",
    "Вікно [low..high] звужується вдвічі щокроку":
        "The window [low..high] halves at every step",

    # --- visualization.steps_table --------------------------------------------
    "крок": "step",
    "знайдено?": "found?",
    "ні": "no",
    "так": "yes",

    # --- visualization.draw_cases ---------------------------------------------
    "{c} кроків": "{c} steps",
    "Аналіз випадків: скільки кроків до результату?":
        "Case analysis: how many steps to the result?",

    # --- visualization.draw_log_explainer -------------------------------------
    "{h} поділів навпіл: log₂ {n} ≈ {h}  →  стільки кроків у гіршому випадку":
        "{h} halvings: log₂ {n} ≈ {h}  →  that many steps in the worst case",
    "Логарифм: скільки разів поділити n навпіл до 1?":
        "Logarithm: how many times do we halve n down to 1?",

    # --- visualization.draw_linear_vs_binary (відтворення конспекту) ----------
    "лінійний пошук": "Linear Search",
    "двійковий пошук": "Binary Search",
    "Порівняння лінійного та двійкового пошуку":
        "Comparison of Linear and Binary Search",
    "кількість елементів (n)": "Number of elements (n)",
    "кількість кроків": "Number of steps",

    # --- visualization.draw_intuition -----------------------------------------
    "вгадали: {m}!": "guessed it: {m}!",
    "{m} < {s} → більше": "{m} < {s} → higher",
    "{m} > {s} → менше": "{m} > {s} → lower",
    "{k} кроків замість {n} — щоразу відкидаємо половину":
        "{k} steps instead of {n} — we drop a half each time",
    "Вгадай число 1–{hi}: називай середину й відкидай половину":
        "Guess a number 1–{hi}: name the middle and drop a half",

    # --- visualization.print_result -------------------------------------------
    "Масив:   {arr}": "Array:   {arr}",
    "Шукаємо: {x}": "Target:  {x}",
    "Результат: індекс {r}   ·   кроків: {c}":
        "Result: index {r}   ·   steps: {c}",

    # --- walkthrough: заголовки/підписи знімків -------------------------------
    "Старт: вікно [0..{h}]": "Start: window [0..{h}]",
    "low = 0, high = {h} — усе вікно активне":
        "low = 0, high = {h} — the whole window is active",
    "arr[mid] = {v} = {x} → знайдено, повертаємо {m}":
        "arr[mid] = {v} = {x} → found, return {m}",
    "arr[mid] = {v} < {x} → low = mid+1 (відкидаємо ліву половину)":
        "arr[mid] = {v} < {x} → low = mid+1 (drop the left half)",
    "arr[mid] = {v} > {x} → high = mid-1 (відкидаємо праву половину)":
        "arr[mid] = {v} > {x} → high = mid-1 (drop the right half)",
    "діапазон порожній → повертаємо -1": "range is empty → return -1",
    "Готово": "Done",
    "знайдено {x} на індексі {i} за {c} кроків":
        "found {x} at index {i} in {c} steps",
    "{x} немає в масиві: -1 за {c} кроків":
        "{x} is not in the array: -1 after {c} steps",

    # --- walkthrough: легенда підсвічування коду ------------------------------
    "активний рядок": "active line",
    "відкидаємо половину": "drop a half",
    "збіг → return mid": "match → return mid",
    "порожньо → return -1": "empty → return -1",

    # --- _common.report / print_saved_location --------------------------------
    "\nРисунки збережено у: {path}": "\nFigures saved to: {path}",

    # --- animation.save_animation (діагностика MP4, рідкісні шляхи) ------------
    "  ({name} пропущено — ffmpeg недоступний; pip install imageio-ffmpeg для відео)":
        "  ({name} skipped — ffmpeg unavailable; pip install imageio-ffmpeg for video)",
    "  ({name} пропущено: {err})": "  ({name} skipped: {err})",

    # --- examples/00_intuition ------------------------------------------------
    "Збережено рисунки інтуїції: відсортований масив і вгадування числа поділом навпіл.":
        "Saved the intuition figures: the sorted array and number guessing by halving.",

    # --- examples/01_intro ----------------------------------------------------
    "Покроковий розбір: шукаємо {x} у масиві {arr}":
        "Step-by-step walkthrough: searching for {x} in {arr}",
    "Журнал: {n} подій, {c} кроків.": "Journal: {n} events, {c} steps.",
    "Таблиця кроків (low/high/mid/arr[mid]/x/знайдено?):":
        "Step table (low/high/mid/arr[mid]/x/found?):",
    "Приклад-драйвер із конспекту:": "Driver example from the notes:",
    "Звірка: binary_search, рекурсія та sorted-індекс дають однаковий результат ✓":
        "Check: binary_search, recursion and the sorted index all agree ✓",

    # --- examples/02_complexity -----------------------------------------------
    "Логарифм і складність двійкового пошуку":
        "Logarithm and the complexity of binary search",
    "Логарифм — це степінь, у який підносимо 2, щоб отримати число:":
        "A logarithm is the power we raise 2 to in order to get a number:",
    "Подвоєння n додає двійковому пошуку лише ОДИН крок:":
        "Doubling n adds only ONE step to binary search:",
    "  n = {n:>9} → до {s} кроків (двійковий) проти {n} (лінійний)":
        "  n = {n:>9} → up to {s} steps (binary) vs {n} (linear)",
    "Контраст із лінійним пошуком: невпорядковані O(n) проти відсортованих O(log n).":
        "Contrast with linear search: unordered O(n) vs sorted O(log n).",
    "Збережено: пояснення логарифма та графік «лінійний проти двійкового».":
        "Saved: the logarithm explainer and the linear-vs-binary chart.",

    # --- examples/03_variants -------------------------------------------------
    "Рекурсивний варіант та межі lower_bound / upper_bound":
        "Recursive variant and bounds lower_bound / upper_bound",
    "Ітеративний і рекурсивний binary_search дають однаковий індекс {r} ✓":
        "Iterative and recursive binary_search give the same index {r} ✓",
    "Дублікати {arr}, шукаємо {x}:": "Duplicates {arr}, searching for {x}:",
    "  binary_search → {r} (якийсь індекс зі збігів)":
        "  binary_search → {r} (some matching index)",
    "  lower_bound  → {lo} (перше входження)":
        "  lower_bound  → {lo} (first occurrence)",
    "  upper_bound  → {hi} (за останнім входженням; куди вставити наступний {x})":
        "  upper_bound  → {hi} (past the last occurrence; where to insert another {x})",
    "  кількість входжень = upper_bound − lower_bound = {cnt}":
        "  number of occurrences = upper_bound − lower_bound = {cnt}",
    "  стандартний bisect: bisect_left={bl}, bisect_right={br} — збігається ✓":
        "  standard bisect: bisect_left={bl}, bisect_right={br} — matches ✓",

    # --- examples/04_animations -----------------------------------------------
    "Генерую GIF/MP4-анімації двійкового пошуку…":
        "Generating GIF/MP4 animations of binary search…",
    "  {name}: {n} кадрів": "  {name}: {n} frames",

    # --- examples/05_code_walkthrough -----------------------------------------
    "Генерую покрокові панелі «код ↔ масив»…":
        "Generating step-by-step code ↔ array panels…",
    "Код ↔ масив: один рядок на кожен крок":
        "Code ↔ array: one row per step",
    "  {name}: сітка, {n} рядків": "  {name}: grid, {n} rows",
    "  {name}: анімація, {n} кадрів": "  {name}: animation, {n} frames",
}
