\# YandexWave — Яндекс Музыка («Моя волна») для World of Warcraft
100% Собран ИИ
Все права на Яндекс Музыку принадлежат Яндексу.

Нативный внутриигровой плеер \*\*Яндекс Музыки («Моя волна»)\*\* в стиле интерфейса World of Warcraft (WoW: Forever / Classic+). Управляйте воспроизведением, переключайте треки, регулируйте громкость и смотрите название текущей композиции прямо в игре, не сворачивая клиент.



\[!\[GitHub Release](https://shields.io)]([https://github.com/IDaXaR/YandexWave/releases/tag/v1.0.0])

\[!\[License: MIT](https://shields.io)](LICENSE)



---



\## ✨ Возможности

\* \*\*Нативный интерфейс в стиле WoW:\*\* Компактное перетаскиваемое окно с рамкой Blizzard, кнопкой у миникарты (перетаскивается ПКМ) и вкладкой в меню модификаций.

\* \*\*Полное управление потоком:\*\* Кнопки `Предыдущий трек`, `Плей`, `Пауза`, `Стоп`, `Следующий трек` и плавный ползунок громкости (`0–100%`).

\* \*\*Живой трек-лист в окне аддона:\*\* Название текущей песни и имя исполнителя отображаются внутри плашки плеера в реальном времени.

\* \*\*Автономность и безопасность:\*\*

&nbsp; \* Не взаимодействует с памятью процесса `Wow.exe` (полностью безопасно для любых серверов).

&nbsp; \* Работает в режиме инкогнито (`private\_mode`), не сохраняя пароли и куки-файлы аккаунта на диске.

&nbsp; \* Прячется в системный трей (рядом с часами) и \*\*автоматически закрывается\*\* при выходе из WoW.



---



\## 🚀 Установка и запуск



1\. \*\*Скачайте релиз\*\* со страницы \[GitHub Releases](https://github.com).

2\. \*\*Установите аддон:\*\* Скопируйте папку `YandexWave` в директорию модификаций вашей игры:

&nbsp;  ```text

&nbsp;  \_forever\_\\Interface\\AddOns\\YandexWave\\

&nbsp;  ```

3\. \*\*Настройте режим экрана в WoW:\*\* В настройках графики игры (`ESC -> Параметры -> Графика`) выберите режим \*\*«Оконный (весь экран)»\*\* (Windowed Fullscreen).

4\. \*\*Запустите аудио-мост:\*\* Запустите \*\*`YandexWave.exe`\*\* из любой папки (установка Python не требуется).

5\. \*\*Войдите в Яндекс ID:\*\* При первом запуске откроется окно Яндекс Музыки — авторизуйтесь в своём аккаунте, после чего окно само свернётся в системный трей.

6\. \*\*Откройте плеер в игре:\*\* Нажмите жёлтую кнопку с динамиком у миникарты или введите в чат \*\*`/ym`\*\*.



---



\## 💬 Команды в чат (Slash Commands)

\* `/ym` или `/wave` — открыть / закрыть окно плеера.

\* `/ym login` — показать / скрыть окно авторизации Яндекс ID.

\* `/ym config` — открыть настройки аддона.



---



\## 🛠️ Сборка из исходников (для разработчиков)



Исходный код фонового аудио-моста находится в папке \[`bridge/`](bridge/). Вы можете проверить его или собрать `.exe` самостоятельно:



```bash

cd bridge

pip install -r requirements.txt

pyinstaller --noconsole --onefile --name "YandexWave" yandex\_wave\_bridge.py

```



---



\## 🌍 English Overview



\*\*YandexWave\*\* is a Blizzard-styled World of Warcraft addon paired with a lightweight Windows tray companion that lets you control \*\*Yandex Music ("My Vibe")\*\* directly inside the game UI without Alt-Tabbing.



\* \*\*Safe by design:\*\* Zero memory reading or DLL injection. Uses screen-space optical telemetry and Windows Media controls.

\* \*\*Privacy first:\*\* Runs in private browser mode without storing session cookies on disk, and automatically terminates when World of Warcraft exits.

\* \*\*Download:\*\* Grab the latest addon archive and `YandexWave.exe` from \[Releases](https://github.com/IDaXaR/YandexWave/releases/tag/v1.0.0).



