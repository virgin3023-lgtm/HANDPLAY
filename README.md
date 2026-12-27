<div align="center">

![HANDPLAY](docs/banner.svg)

**Игровая студия с управлением ладонью через веб-камеру**

[Игры](#игры) · [Быстрый старт](#быстрый-старт) · [Разработка](#разработка) · [Лицензия](#лицензия)

![Windows](https://img.shields.io/badge/Windows-x64-334155?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-91D8C2?style=flat-square)
[![Tests](https://github.com/virgin3023-lgtm/HANDPLAY/actions/workflows/tests.yml/badge.svg)](https://github.com/virgin3023-lgtm/HANDPLAY/actions/workflows/tests.yml)

</div>

## О проекте

HANDPLAY превращает движения кисти в игровые команды. OpenCV получает видео, MediaPipe определяет точки руки, а приложение фильтрует координаты и распознаёт жесты.

## Игры

| Игра | Цель |
| --- | --- |
| **Fruit Slash** | Собирайте фрукты, избегайте опасных целей и проходите 12 уровней. |
| **Gravity Lab** | Переносите энергетические ядра через препятствия на 15 уровнях. |

Доступны два режима управления, калибровка ладони и автоматический показ без камеры.

## Быстрый старт

Для Windows x64 установите приложение с помощью `HANDPLAY-Setup.exe`. Включите камеру, удерживайте ладонь спокойно во время калибровки и выберите игру.

Для запуска из исходников нужны Python 3.12 и веб-камера.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

## Разработка

![Схема обработки жестов](docs/architecture.svg)

<details>
<summary>Тесты и сборка</summary>

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\build_windows.ps1
~~~

Для сборки установщика установите Inno Setup 6 и укажите путь к компилятору в `build_installer.ps1`.

~~~powershell
.\build_installer.ps1
~~~

</details>

## Лицензия

Исходный код HANDPLAY распространяется по [лицензии MIT](LICENSE). Шрифт DejaVu Sans поставляется со своей [лицензией](assets/fonts/LICENSE_DEJAVU). Модель MediaPipe включена как сторонний ресурс.
