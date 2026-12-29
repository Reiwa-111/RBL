# last verified: v0.8.2 | 2026.12.29 | 0.8.2 IDE WORKFLOW

## RBL Studio — нативная IDE

Desktop IDE RBL Studio — приложение на C++20, wxWidgets 3.2 и `wxStyledTextCtrl`/Scintilla. Отдельный Rust `rbl-studio-worker` управляет compiler/toolchain-процессами через ограниченный NDJSON-протокол. Эти wx GUI и worker — единственный desktop frontend RBL Studio: Cargo workspace собирает только `rbl-studio-worker`, а launchers не имеют fallback executable. Chromium, Electron и встроенный WebView не используются. Локально собранные Windows/Linux application payloads могут включать app-local CPython 3.14.10 для backend-действий; явный `RBL_PYTHON` имеет приоритет. Для разработки из исходного checkout по-прежнему нужен Python 3.9+. Нативный first-run setup wizard проверяет application root, worker, Python runtime и compiler toolchain, сохраняет начальные per-user настройки и может асинхронно запустить платформенный Install / Repair, если доступен полный installer payload. Wizard можно повторно открыть из Settings; source checkout остаётся отдельным development path, если installer payload отсутствует.

Рабочий цикл включает многооконный Scintilla editor, дерево проекта, Find/Replace (Match Case, Whole word, Find Regex и In-selection), Find in Files, палитру команд, Quick Open, навигацию по диагностике, вывод задач и console-native stdin/EOF. Полноценный language server, семантическое автодополнение, рефакторинги и встроенный debugger пока не реализованы.

## Запуск

Linux:

```bash
bash RBLStudio.sh
```

Windows PowerShell:

```powershell
.\RBLStudio.cmd
```

Основные CMD/VBS/SH launchers предпочитают checkout payload (`bin/win-x86_64/studio` в Windows, `bin/linux-x86_64/studio` в Linux), затем установленный layout, где он применим, затем указатель последней успешной сборки (`build/output/wx-ui-current-*.path`). Fallback frontend отсутствует. В Linux нужны wxWidgets/GTK и рабочая графическая среда X11 или Wayland.

Для Linux-установки без зависимости от host GTK используй [инструкцию Flatpak](linux-packaging.md). В ней объявлен GNOME Platform runtime, поэтому Flatpak устанавливает GTK внутрь sandbox приложения. Native shell installer по-прежнему требует host GTK 3 runtime.

**Сборка для разработки в Windows:** используется MSYS2 UCRT64 wxWidgets 3.2 и закреплённый в репозитории Binutils overlay. `tools/build_wx_ide.ps1` собирает C++ GUI и Rust worker, копирует необходимые runtime DLL, размещает полный app-local CPython и toolchain в `build/output/wx-ui-win` и обновляет `build/output/wx-ui-current-win.path`. Скрипт не перезаписывает `bin/win-x86_64/studio`; checkout payload нужно обновлять явно при выпуске пересборки. При использовании готового portable payload MSYS2 не требуется в `PATH`.

## Работа с документами

- Текстовые файлы любого расширения открываются через **File → Open**. Они также доступны в дереве проекта; сканирование ограничено 1 500 элементами на каталог и 50 000 узлами глобально. Сворачивание и повторное раскрытие папки пересканирует её, поэтому внешние изменения становятся видны. File watching в сборке MSYS2 wxWidgets недоступен (`wx/fs_watcher.h` отсутствует, `wxUSE_FILESYSTEM_WATCHER=0`).
- Текстовые документы поддерживают UTF-8, UTF-8 BOM, UTF-16 LE и UTF-16 BE. При сохранении сохраняются кодировка, BOM и стиль переводов строк (LF, CRLF или CR). Внутри редактора переводы строк нормализованы к LF. Для смешанных LF/CRLF/CR используется первый обнаруженный стиль; если его восстановление превышает файловый лимит, применяется LF.
- Файлы с NUL/binary-контентом, некорректным UTF-8/UTF-16 и неподдерживаемыми ANSI-кодировками не открываются как текст.
- Ограничения документов: 16 MiB на файл, 64 MiB совокупного текста редактора и максимум 32 вкладки. Перед сохранением проверяется точный размер в исходной кодировке, включая BOM и переводы строк. Это защитные лимиты, а не гарантия соблюдения отдельной цели приёмки 512 MiB для всего дерева процессов.
- Подсветку синтаксиса RBL можно включать и выключать в Settings. Другие расширения отображаются как обычный текст. Редактор поддерживает мягкий перенос строк, направляющие отступов, направляющие блоков, компактный режим, номера строк, размер шрифта и ширину табуляции. В Windows редактор использует нативные тёмные scrollbars.
- Save и Save As не ограничивают расширение: можно сохранять `.txt`, `.md`, `.json`, `.py`, `.rs`, `.toml` и другие текстовые документы.
- Создать обычный текстовый документ можно через **File → New Text File**; новый RBL-документ создаётся через **File → New**.

**Компилятор работает исключительно с `.rbl`.** Run, Build, Check и ASM отклоняют файлы с другими расширениями. Обычные текстовые файлы при этом можно открывать и сохранять без переименования или попытки компиляции.

## Навигация и горячие клавиши

| Клавиши | Действие |
|---|---|
| `Ctrl+N` | Новый RBL-документ |
| `Ctrl+O` | Открыть любой файл |
| `Ctrl+Shift+O` | Открыть каталог проекта |
| `Ctrl+S` | Сохранить |
| `Ctrl+Shift+S` | Сохранить все открытые документы |
| File → Save As | Сохранить под другим именем/расширением |
| `Ctrl+Z` / `Ctrl+Y` (`Ctrl+Shift+Z`) | Undo / Redo по всему документу, включая Replace/Replace All и переходы между окнами больших файлов |
| `Ctrl+F` | Найти в документе |
| `Esc` | Закрыть панель Find и вернуть фокус в редактор |
| `Ctrl+H` | Заменить в документе |
| `Ctrl+G` | Перейти к строке |
| `Ctrl+P` | Быстро открыть файл проекта |
| `Ctrl+Shift+P` | Палитра команд |
| `Ctrl+Shift+F` | Поиск по файлам проекта |
| `F5` | Запустить активный `.rbl` |
| `Ctrl+B` | Сборка активного `.rbl` |
| `F7` | Проверка активного `.rbl` |
| `Ctrl+T` | Запуск тестов проекта |
| `Ctrl+Shift+T` | Запуск benchmark |
| `Ctrl+W` | Закрыть текущую вкладку |
| `Shift+F5` | Остановить активную задачу |
| `F1` | Краткая справка по RBL |
| `Tab` / `Shift+Tab` | Отступ / снятие отступа текущей строки |
| Клик по `▾` / `▸` в gutter | Свернуть / развернуть RBL-блок |

Project Tree заполняется лениво при раскрытии каталога, но само перечисление выполняется синхронно в UI-потоке: медленные сетевые или съёмные каталоги могут временно задержать окно. Find in Files выполняется в отдельном потоке и ограничен 100 000 записей, 128 MiB суммарного сканирования, 2 MiB на файл, 10 000 результатов и глубиной рекурсии 32. Symlink и generated-каталоги исключаются; отмена не выдаёт частичную последнюю строку. Клик по результату или диагностике открывает файл и переводит курсор к нужной позиции.

## Панели и настройки

- **Project** — лениво заполняемое дерево проекта, раскрытие/сворачивание папок (повторное раскрытие пересканирует), ручное обновление и отсутствие file watcher.
- **Editor** — горизонтальная полоса вкладок с акцентным подчёркиванием активной вкладки, dirty-маркер, поиск/замена, номера строк, направляющие блоков, компактный режим, позиция курсора и кодировка.
- **Run / Problems / Console / Search** — отдельные dockable tool windows. Диагностика разбирается из вывода worker, включая сообщения только в stderr, и позволяет перейти к исходной позиции.
- **Command palette** — быстрый доступ к основным операциям без поиска по меню.
- **Settings** — шесть UI-тем: RBL Dark, RBL Light, Nord, Monokai, High Contrast и System (следует оформлению ОС); независимая цветовая схема редактора; компактный режим; размер шрифта, ширина табуляции, номера строк, подсветка RBL, направляющие отступов, направляющие блоков, мягкий перенос строк, автоматические проверки, сохранение перед Run/Build/Assembly и режим Windows toolchain/WSL. Layout окна и workspace сохраняются между запусками.
- **View** — показать/скрыть Project и Run/Output, восстановить исходную компоновку.

Scintilla предоставляет нативное выделение, undo/redo, номера строк, folding, сопоставление скобок, прокрутку по горизонтали/вертикали и направляющие блоков. При сохранении приложение сохраняет метаданные кодировки и переводов строк поддерживаемых текстовых файлов. Нижняя статус-панель — фиксированная сгруппированная полоса 21 DIP: рабочая папка слева; состояние задачи, позиция курсора, кодировка и backend справа. Высота тулбара зафиксирована, действия файла и инструментов находятся слева, а одна умная кнопка Run/Stop справа переключается на Stop во время задачи; Check, Build, ASM, Tests и Bench находятся в меню Run и сохраняют горячие клавиши.

Для структурных блоков RBL доступны маркеры folding и направляющие отступов. Собственный scanner является приближённым и не использует parser компилятора; необычный или некорректный исходный код может сворачиваться иначе, чем его интерпретирует компилятор.

При запуске RBL с `input()` редактором stdin становится сама консоль: наберите текст у приглашения и нажмите Enter, чтобы отправить строку, или Ctrl+D, чтобы отправить EOF для программ, читающих до конца потока. Напечатанный вывод и сообщения IDE — защищённые диапазоны; введённый текст незащищён и выделен акцентным цветом. На POSIX защита диапазонов — no-op. `print()` и `input(prompt)` сбрасывают stdout, поэтому приглашения и предыдущий вывод видны до следующего ввода.

Команда **Stop** отменяет активную задачу. Worker остаётся запущенным между задачами и перезапускается только при необходимости по lifecycle.

Перед перезаписью приложение проверяет внешние изменения файла и предупреждает, если сохранение разделит файл с несколькими hard links. Project Tree, Find in Files и Save используют ограниченный обход и проверки файловой идентичности. На Linux сохранение существующего файла требует `renameat2(RENAME_EXCHANGE)`; файловые системы без поддержки завершают операцию fail-closed с `operation_not_supported`, без безусловного fallback через `renameat`. Это намеренное ограничение доступности ради безопасности; первое сохранение нового файла по-прежнему использует эксклюзивный `linkat`. Подмена destination symlink во время exchange теперь определяется без следования по ссылке, что позволяет безопасно выполнить rollback при совпадении идентичности обеих записей. Windows применяет `ReplaceFileW` с recovery artifacts и проверками identity, но path-based замена target не является полноценным compare-and-swap. Подробности и ограничения — в инженерном аудите.

## Проверка и измерения

Сборка Windows UCRT64:

```powershell
.\tools\build_wx_ide.ps1
```

Сборка Linux/WSL:

```bash
./tools/build_wx_ide.sh
```

Двухчасовой Windows resource acceptance запускается командой `python benchmarks/wx_resource_acceptance.py --duration 7200 --interval 1 --cycle-interval 60 --max-ui-ping-ms 500`. CSV содержит метрики дерева процессов, handles, GDI/USER objects и отзывчивости UI. Методика и контекст измерений приведены в [отчёте по ресурсам IDE](../../../benchmarks/IDE_RESOURCE_USAGE.md). Для диагностики backend используйте `python3 rbl.py doctor` или **Run → Toolchain doctor**.

GitHub Release `v0.8.0-r2` публикует непосредственно source tree соответствующего тега и остаётся опубликованным релизом 0.8.0. RBL Studio 0.8.1 опубликован как [`v0.8.1`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1) 2026-11-17. В 0.8.1 добавлены нативный first-run setup/installer wizard и проверенный на Ubuntu 24.04 build wxWidgets GUI + Rust worker с native shell install. RBL Studio 0.8.2 — финальная релизная версия на этой опубликованной базе, готовая к публикации tagged source tree; GitHub tag/release будет указан после фактического завершения публикации. Корневой VERSION, CLI и compiler binaries сообщают 0.8.2.

Текущие evidence 0.8.2: Windows CTest 16/16; полный набор `python rbl.py test` проходит 64/64 прямых regression cases RBL и 63/63 compiler diagnostics; corpus checker проходит 131 исходник (60 примеров и 71 compiler-test исходник: 124 positive и 7 ожидаемых rejects); wx visual consistency 47/47; DPI static checks 12/12; theme smoke 6/6 по всем шести темам; close probes 6/6 с чистым выходом. Один fixture с расширением `.RBL` не является исходником языка: это тестовые данные IDE project search, он исключён из corpus checker. Рабочее дерево 0.8.2 добавляет цикл WP-A..I (отбрасывание устаревших кадров по `request_id`, исправления reopen/auto-check, очистка Problems на каждую задачу, отмена Find in Files и лимиты stderr, очистка snapshot, Whole word/Regex/In-selection, тема System, console-native stdin с защищённым выводом, умный тулбар Run/Stop, сгруппированная статус-панель 21 DIP, нативные тёмные scrollbars, компактный режим, направляющие блоков и переработка High Contrast), исправление обрезания артефактов вкладок, чистое закрытие через `worker_->Detach()` и оптимизации быстрых путей компилятора. Прежний Rust desktop frontend удалён из дерева, Cargo manifests, тестов, лицензий и launchers.

На базовой линии 0.8.1/0.8.0 Windows SaveDocument прошёл 27/27 на изолированном fixture; resource smoke прошёл на 60/120/300 секундах с 32 документами, четырьмя типами задач и штатным завершением GUI/worker (300-секундный запуск завершил 84 цикла). Для 0.8.2 пользователь подтвердил PASS для двухчасового (7 200 секунд) resource soak, live mixed-DPI acceptance и Linux CTest после декабрьских изменений; сырые артефакты soak и подробный CTest log в этом проходе независимо не перепроверялись. Live keyboard-only Quick Open test прошёл на поставляемом Windows GUI: Ctrl+P, фокус и фильтр поиска, Down/Up, Enter для открытия и Esc для отмены. Live ENOSPC retry acceptance прошёл на Ubuntu 24.04 побайтно (8 322 байта); pristine-VM run остаётся исключённым как невыполнимый и не отмечен PASS. Для двух worker P2 implementation findings внесены исправления: очистка активных snapshot координируется cross-process lifecycle lock, а отброшенный вывод сообщается отдельным task-scoped событием и отображается GUI. Выполнена нативная Windows Release-сборка, заменившая GUI и worker. Windows CTest прошёл 16/16, native worker suite — 33/33, включая реальный LockFileEx contention. Native NDJSON lifecycle, backpressure/recovery, shutdown ordering и GUI-worker startup прошли. RBLStudio.cmd и RBLStudio.vbs прошли проверку Unicode-пути с пробелами и штатного закрытия; VBS launcher исправлен, чтобы IDE-окно оставалось видимым. Тест `tests/wx_gui_output_truncation.py` на установленной GUI проверяет видимое предупреждение, фильтрацию по request_id, точные счётчики потерь и отсутствие ложного предупреждения для следующей задачи. Pristine-VM acceptance исключён как невыполнимый и не отмечен PASS. Flatpak payload и sandbox CLI проверены локально на базе 0.8.1, но Flatpak GUI/portal path и Flathub publication не объявляются принятыми. File watching в сборке MSYS2 wx недоступен, поэтому пересканирование при сворачивании/раскрытии — поставляемый fallback. Third-party notices и provenance остаются в репозитории; обязательства при распространении bundled binaries отделены от source-only GitHub publication policy. Binutils 2.47-4 остаётся без upstream-патча; CVE-2026-90801 больше не блокирует 0.8.2 в принятом owner scope (только compiler-generated COFF; это не upstream fix). MSYS2 всё ещё перечисляет CVE для 2.47-5, Debian указывает 2.47.50.20261212-1 как unfixed. Windows `ReplaceFileW` destination-leaf race и POSIX-файловые системы без atomic exchange остаются задокументированными ограничениями; POSIX save работает fail-closed. Актуальные evidence: [инженерный аудит](../explanation/ide-engineering-audit.md) и [release manifest](../../../RELEASE_MANIFEST.txt).


## Известные ограничения

- ANSI/code-page файлы нужно предварительно преобразовать в UTF-8 или UTF-16. Автоопределение кодовой страницы без BOM намеренно не выполняется, чтобы не портить текст неверной догадкой.
- Отображение и редактирование бинарных форматов не поддерживается.
- File watching в сборке MSYS2 wxWidgets недоступен; сверните и снова раскройте папку проекта, чтобы пересканировать её.
- Подсветка других языков, полноценное автодополнение, symbol index, rename/refactor и debugger пока отсутствуют.
- Для очень больших файлов (>16 MiB) используйте внешний просмотрщик или разделите файл; IDE намеренно отказывается загружать их, чтобы не выходить из заданного бюджета памяти.

## Реализация frontend и notices

У RBL Studio один native desktop frontend: GUI на C++20/wxWidgets 3.2/Scintilla
в `rbl-ide/wx-ui/` с отдельным Rust `rbl-studio-worker`. Cargo workspace
собирает только этот worker, а launchers не имеют fallback executable.

Реализация frontend, инструкции сборки, исторические записи тестов и
оставшиеся инженерные критерии приёмки описаны в
[`rbl-ide/wx-ui/README.md`](../../../rbl-ide/wx-ui/README.md). Corresponding-source
archives не являются deliverables или gate для GitHub source release. Храните
[`wx third-party inventory`](../../../rbl-ide/wx-ui/THIRD_PARTY_NOTICES.md) и
применимые license notices в репозитории; обязанности при распространении
бинарных third-party компонентов рассматриваются отдельно.

## Историческая запись приёмки IDE — 2026-11-11

Windows SaveDocument прошёл 27/27 с изолированным fixture. Resource smoke на
60/120/300 секундах прошёл с 32 документами и настоящим path-backed
`resource-task.rbl`; проверялись Check, Build, Run и Tests. Результаты: 85/16,
142/32 и 316/84 samples/task cycles соответственно. В 300-секундном запуске
GUI завершился с кодом 0, worker завершился штатно, максимум Working Set —
282.7 MiB, Private Bytes — 208.0 MiB, UI ping max — 0.9 ms.

Попытка 7 200 секунд завершилась до sampling из-за того, что harness не получил
фокус notebook. Повторный запуск не выполнялся после прямой просьбы пользователя не запускать IDE снова. Это исторический checkpoint от 2026-11-11. Позднее пользователь подтвердил успешное завершение двухчасового soak; текущий статус — PASS по подтверждению пользователя. Pristine-VM и интерактивный Flatpak GUI/portal остаются непроверенными. Историческая попытка не заменяет этот более поздний результат.

В Windows Save исправлен отдельный LOW edge с orphan temp: при ошибке записи,
flush или получения metadata временный файл помечается на удаление через его
ещё открытый handle. Если безопасное удаление не удаётся, путь остаточного файла
выводится пользователю. Path-based `ReplaceFileW` race и CVE-2026-90801 остаются
release blockers. См. актуальный `verification/2026-11-11-Gate-E/GATE_E_REVIEW.md`
и `RELEASE_MANIFEST.txt`.
