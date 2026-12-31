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

HANDPLAY turns hand movements into arcade controls using a standard webcam. Calibrate your reach, follow your index finger in Fruit Slash, or guide energy cores in Gravity Lab.

### Arcade

| Game | Challenge |
| --- | --- |
| **Fruit Slash** | Slice fruit, avoid hazards and progress through 12 levels. |
| **Gravity Lab** | Guide energy cores through obstacles across 15 levels. |

The pointer filters small tracking jitters and predicts a short distance ahead during a deliberate movement. The automatic demo runs without a camera.

### Quick install · No Python required

1. Download [HANDPLAY-Setup.exe](https://github.com/virgin3023-lgtm/HANDPLAY/releases/download/v1.13.0/HANDPLAY-Setup.exe) from the latest release.
2. Open the installer on Windows x64 and follow the setup wizard. Python is not needed.
3. Launch HANDPLAY from the Start menu. Choose a game from **Games** or the cards on **Overview**.
4. Allow camera access and calibrate your hand if prompted.

In **Fruit Slash**, point with your index fingertip and swipe through fruit. Avoid red hazards. In **Gravity Lab**, move your palm to guide a core; pinch to grab and open your hand to release. Choose **Demo** to watch the games without a camera.

Use the automatic demo to preview the arcade without a camera. The installer includes the application runtime.

### How it works

![Hand tracking pipeline](docs/architecture.svg)

OpenCV captures camera frames. MediaPipe estimates hand landmarks. HANDPLAY smooths the pointer, predicts its near-term motion and maps hand position and gestures to game actions.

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

HANDPLAY превращает движения руки в управление игровой аркадой с помощью обычной веб-камеры. В Fruit Slash прицел следует за указательным пальцем, а в Gravity Lab ладонь перемещает энергетические ядра.

### Аркада

| Игра | Задача |
| --- | --- |
| **Fruit Slash** | Разрезайте фрукты, избегайте опасных целей и пройдите 12 уровней. |
| **Gravity Lab** | Проводите энергетические ядра через препятствия на 15 уровнях. |

Указатель сглаживает мелкую дрожь и немного предсказывает движение. Автоматическое демо запускается без камеры.

### Быстрая установка · Python не нужен

1. Скачайте [HANDPLAY-Setup.exe](https://github.com/virgin3023-lgtm/HANDPLAY/releases/download/v1.13.0/HANDPLAY-Setup.exe) из последнего релиза.
2. Запустите установщик на Windows x64 и пройдите мастер установки. Python устанавливать не нужно.
3. Откройте HANDPLAY через меню «Пуск». Выберите игру во вкладке **Игры** или на карточках в **Обзоре**.
4. Разрешите доступ к камере и откалибруйте руку, если приложение попросит.

В **Fruit Slash** укажи на фрукт кончиком указательного пальца и проведи пальцем сквозь него. Красных ловушек избегай. В **Gravity Lab** перемещай ядро ладонью; щипок захватывает его, раскрытая ладонь отпускает. Вкладка **Демо** показывает игры без камеры.

Автоматическое демо можно посмотреть без камеры. Установщик содержит среду для запуска приложения.

### Как это работает

OpenCV получает кадры камеры. MediaPipe определяет ключевые точки руки. HANDPLAY сглаживает прицел, предсказывает ближайшее движение и преобразует положение руки и жесты в игровые действия.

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
