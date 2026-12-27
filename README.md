<div align="center">

![HANDPLAY](docs/banner.svg)

**Play with your hands. A webcam-powered arcade for Windows.**

[English](#en) · [Русский](#ru)

![Windows](https://img.shields.io/badge/Windows-x64-334155?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-91D8C2?style=flat-square)
[![Tests](https://github.com/virgin3023-lgtm/HANDPLAY/actions/workflows/tests.yml/badge.svg)](https://github.com/virgin3023-lgtm/HANDPLAY/actions/workflows/tests.yml)

</div>

<a id="en"></a>

## English

HANDPLAY turns hand movements into arcade controls using a standard webcam. Track your palm, calibrate your reach and play two gesture-controlled games.

### Arcade

| Game | Challenge |
| --- | --- |
| **Fruit Slash** | Slice fruit, avoid hazards and progress through 12 levels. |
| **Gravity Lab** | Guide energy cores through obstacles across 15 levels. |

Two control modes, calibration and an automatic demo help you explore the experience.

### Quick install · No Python required

1. Get **HANDPLAY-Setup.exe** from the project owner or the repository's Releases page when a release is available.
2. Open the installer on Windows x64 and follow the setup wizard.
3. Launch HANDPLAY from the Start menu and allow camera access.
4. Hold your palm steady during calibration, then choose a game.

Use the automatic demo to preview the arcade without a camera. The installer includes the application runtime.

### How it works

![Hand tracking pipeline](docs/architecture.svg)

OpenCV captures camera frames. MediaPipe estimates hand landmarks. HANDPLAY smooths the tracked position and maps gestures to game actions.

<details>
<summary>Run from source and build</summary>

Install Python 3.12 and run these commands from the repository folder in PowerShell.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

Run tests and build the Windows application.

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\build_windows.ps1
~~~

To build the installer, install Inno Setup 6 and set the compiler path in `build_installer.ps1`.

~~~powershell
.\build_installer.ps1
~~~

</details>

---

<a id="ru"></a>

## Русский

HANDPLAY превращает движения руки в управление игровой аркадой с помощью обычной веб-камеры. Откалибруйте ладонь и попробуйте две игры с жестовым управлением.

### Аркада

| Игра | Задача |
| --- | --- |
| **Fruit Slash** | Разрезайте фрукты, избегайте опасных целей и пройдите 12 уровней. |
| **Gravity Lab** | Проводите энергетические ядра через препятствия на 15 уровнях. |

Два режима управления, калибровка и автоматическое демо помогают освоиться.

### Быстрая установка · Python не нужен

1. Получите **HANDPLAY-Setup.exe** у автора проекта или на странице Releases, когда там появится релиз.
2. Откройте установщик на Windows x64 и пройдите мастер установки.
3. Запустите HANDPLAY через меню «Пуск» и разрешите доступ к камере.
4. Удерживайте ладонь спокойно при калибровке, затем выберите игру.

Автоматическое демо можно посмотреть без камеры. Установщик содержит среду для запуска приложения.

### Как это работает

OpenCV получает кадры камеры. MediaPipe определяет ключевые точки руки. HANDPLAY сглаживает положение и преобразует жесты в игровые действия.

<details>
<summary>Запуск из исходников и сборка</summary>

Установите Python 3.12 и выполните команды в PowerShell из папки проекта.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

Тесты и сборка приложения для Windows.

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

### License · Лицензия

The source code is available under the [MIT License](LICENSE). Third-party assets retain their respective licenses.

Исходный код распространяется по [лицензии MIT](LICENSE). Сторонние материалы сохраняют свои лицензии. Для DejaVu Sans см. [лицензию шрифта](assets/fonts/LICENSE_DEJAVU).

<div align="center">

[↑ English](#en) · [↑ Русский](#ru)

</div>
