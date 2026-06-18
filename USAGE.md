# Швидкий старт

**🇺🇦 Українська**  ·  [🇬🇧 English](USAGE.en.md)

> Частина документації проєкту [«Двійковий (бінарний) пошук: покроковий розбір»](README.md). Тут — команди встановлення, запуску прикладів і тестів. Структуру репозиторію див. у [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

> **Потрібен Python ≥ 3.8.** Код використовує `from __future__ import annotations`, тож працює на 3.8+ (розробляється й тестується на 3.12).

```bash
# 1. Залежності
pip install -r requirements.txt
# або встановити пакет у режимі розробки:
pip install -e .
# (опційно) MP4-відео анімацій без root — додає ffmpeg із пакета imageio-ffmpeg:
pip install -e ".[video]"

# 2. Відтворити всі рисунки й текстові виводи (українською → docs/images/)
python examples/00_intuition.py          # інтуїція: вгадай число + одне звуження вікна
python examples/01_intro.py              # основний випадок [1..24], шукаємо 15 (покроковий розбір)
python examples/02_complexity.py         # логарифм, складність O(log n) + графік проти лінійного
python examples/03_variants.py           # рекурсія + межі lower_bound/upper_bound на дублікатах
python examples/04_animations.py         # анімації GIF+MP4: пошук у русі (знайдено / відсутній)
python examples/05_code_walkthrough.py   # панелі «код ↔ масив»
python examples/06_full_walkthrough.py   # повне трасування (8 кадрів) + авто-блок у README

# 3. Те саме англійською (→ docs/images/en/) — додайте аргумент `en`:
python examples/01_intro.py en
python examples/04_animations.py en
```

Сім скриптів разом генерують **21 статичний рисунок** (`.png`), **4 GIF-анімації** (`.gif`) і **4 MP4-відео** (`.mp4`) у [`docs/images/`](docs/images) та друкують текстові виводи в консоль; з аргументом `en` ті самі медіа англійською потрапляють у [`docs/images/en/`](docs/images/en). Приклад `06_full_walkthrough.py` додатково оновлює блок повного трасування в README між маркерами `<!-- WALKTHROUGH:START/END -->` (ідемпотентно). Виконуються за кілька секунд (анімації — до пів хвилини). **MP4** кодуються лише за наявності `ffmpeg` (системного або з `imageio-ffmpeg`); без нього збираються самі GIF — збірка не падає.

Перевірити коректність алгоритму (результати звірено з лінійним скануванням, `bisect` і рекурсією):

```bash
python tests/test_core.py     # коректність ядра (без зовнішніх залежностей)
python tests/test_smoke.py    # smoke: рендер, GIF та i18n не падають (matplotlib, pillow)
# або обидва через pytest (pip install -e ".[dev]"):
pytest
```

Тести `test_core.py` покривають: `binary_search` повертає правильний індекс (значення на ньому дорівнює `x`) або `-1`; рекурсивний варіант дає той самий результат; межі `lower_bound`/`upper_bound` збігаються з `bisect.bisect_left`/`bisect.bisect_right` (зокрема на дублікатах); кількість кроків `≤ ⌊log2 n⌋ + 1`; результати збігаються з лінійним скануванням на тих самих **відсортованих** даних; `is_sorted` ловить непорядок; крайові випадки (порожній масив, один елемент, краї, поза межами) і серію випадкових відсортованих масивів. Smoke-тести `test_smoke.py` перевіряють, що всі функції малювання (зокрема кадр вікна, графік порівняння й пояснення логарифма) і збірка GIF виконуються без помилок, інваріант повного трасування тримається, а **всі кириличні підписи мають англійський переклад** (аудит `missing_translations`).

Мінімальне використання як бібліотеки:

```python
from binary_search import binary_search, lower_bound, upper_bound, count_steps

arr = [1, 3, 5, 8, 10, 12, 15, 18, 20, 22, 24]
print(binary_search(arr, 15))             # 6
print(count_steps(arr, 15))               # 3
print(binary_search([2, 3, 4, 10, 40], 10))  # 3
print(lower_bound([1, 2, 2, 2, 3, 4], 2)) # 1 (перше входження)
print(upper_bound([1, 2, 2, 2, 3, 4], 2)) # 4 (за останнім входженням)
```
