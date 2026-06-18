"""Приклад 3 — варіанти й дублікати: рекурсія та межі ``lower_bound`` / ``upper_bound``.

* **Рекурсивний** :func:`binary_search_recursive` дає той самий індекс, що й
  ітеративна версія (наочний «розділяй і володарюй»).
* На масиві з **дублікатами** базовий :func:`binary_search` повертає **якийсь**
  індекс зі збігів, а межі :func:`lower_bound` / :func:`upper_bound` знаходять
  **перше** й **за останнім** входження — як стандартний модуль ``bisect``.

Друкує всі індекси (саме вони — у README) і звіряє межі з ``bisect.bisect_left`` /
``bisect.bisect_right``. Рисунок зберігається в ``docs/images/``.

Запуск:  ``python examples/03_variants.py``      (українською → docs/images/)
         ``python examples/03_variants.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
import bisect

from _common import print_saved_location, save_figure
from _searches import DUPLICATES, INTRO

from binary_search.core import (  # noqa: E402
    binary_search,
    binary_search_recursive,
    lower_bound,
    upper_bound,
)
from binary_search.i18n import t  # noqa: E402
from binary_search.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_search_window,
    format_value,
)


def main() -> None:
    configure_style()

    print(t("Рекурсивний варіант та межі lower_bound / upper_bound"))
    print()

    # 1) ітеративний vs рекурсивний — однаковий індекс
    it = binary_search(INTRO.array, INTRO.target)
    rec = binary_search_recursive(INTRO.array, INTRO.target)
    assert it == rec
    print(t("Ітеративний і рекурсивний binary_search дають однаковий індекс {r} ✓").format(r=it))
    print()

    # 2) дублікати: базовий пошук vs межі
    arr, x = DUPLICATES.array, DUPLICATES.target
    bs = binary_search(arr, x)
    lo = lower_bound(arr, x)
    hi = upper_bound(arr, x)
    bl = bisect.bisect_left(arr, x)
    br = bisect.bisect_right(arr, x)
    assert (lo, hi) == (bl, br)

    print(t("Дублікати {arr}, шукаємо {x}:").format(arr=array_str(arr), x=format_value(x)))
    print(t("  binary_search → {r} (якийсь індекс зі збігів)").format(r=bs))
    print(t("  lower_bound  → {lo} (перше входження)").format(lo=lo))
    print(t("  upper_bound  → {hi} (за останнім входженням; куди вставити наступний {x})").format(
        hi=hi, x=format_value(x)))
    print(t("  кількість входжень = upper_bound − lower_bound = {cnt}").format(cnt=hi - lo))
    print(t("  стандартний bisect: bisect_left={bl}, bisect_right={br} — збігається ✓").format(
        bl=bl, br=br))
    print()

    # рисунок: масив із дублікатами, базовий збіг зелений, межі в заголовку
    title = (f"binary_search → {bs},   lower_bound → {lo},   upper_bound → {hi}")
    save_figure(draw_search_window(arr, target=x, low=lo, high=hi - 1, found=bs,
                                   title=title),
                "variants_duplicates.png")

    print_saved_location()


if __name__ == "__main__":
    main()
