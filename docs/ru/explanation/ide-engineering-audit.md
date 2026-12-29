# last verified: v0.8.2 | 2026.12.29 | CURRENT IDE ACCEPTANCE / 0.8.2 RELEASE READINESS

# RBL Studio 0.8.2 — инженерный аудит и статус готовности

Дата фиксации: 2026-12-29. Это актуальный инженерный статус, а не разрешение на
публикацию. RBL Studio 0.8.1 опубликован 2026-11-17 как [`v0.8.1`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1);
`v0.8.0-r2` остаётся предыдущим source snapshot версии 0.8.0.

## Текущий статус — 0.8.2

**RBL Studio 0.8.2 — финальная релизная версия на базе опубликованной 0.8.1, готовая к предусмотренной публикации tagged source tree.** Создание GitHub tag/release — отдельный заключительный шаг, который ещё не выполнен. GUI на wxWidgets 3.2 + Scintilla с отдельным Rust worker — единственный desktop frontend: прежнее Rust-приложение удалено из дерева исходников вместе с Cargo-целью, опциональной feature и GUI-only зависимостями, а launchers не имеют fallback executable. Cargo собирает только `rbl-studio-worker`.

Текущие evidence 0.8.2 в этом рабочем пространстве: Windows CTest 16/16; полный `python rbl.py test` проходит 64/64 прямых regression cases RBL и 63/63 compiler diagnostics; native Windows worker проходит `cargo test` 33/33, включая cross-process LockFileEx, Windows GNU Clippy `-D warnings` проходит; corpus checker проходит 131 исходник (60 примеров и 71 compiler-test исходник; 124 positive, 124 assembled и 7 ожидаемых rejects). Один fixture с расширением `.RBL` намеренно исключён: это обычный текст для IDE project search, а не исходный код языка. wx visual consistency 47/47; DPI static checks 12/12; theme smoke 6/6 по всем шести темам; close probes 6/6 с чистым выходом (idle, saved file, unsaved discard, diagnostics, active task cancel и deferred Find in Files). Поставляемые GUI и worker в `bin/win-x86_64/studio/` пересобраны из текущих исходников 2026-12-29; CMD/VBS launchers проверены на передачу Unicode-пути с пробелами и штатное закрытие GUI с одним worker child. Рабочее дерево 0.8.2 содержит цикл WP-A..I и декабрьские исправления: отбрасывание устаревших кадров worker по `request_id`, исправления reopen и auto-check, очистка Problems на каждую задачу, отмена Find in Files и лимиты stderr, очистка устаревших snapshot-файлов, Whole word/Find Regex/In-selection, тема System, console-native stdin с защищёнными диапазонами вывода, умный тулбар Run/Stop справа, сгруппированная статус-панель 21 DIP, нативные тёмные scrollbars, акцентное подчёркивание активной вкладки, компактный режим, направляющие блоков, переработка High Contrast, исправление обрезания артефактов вкладок и чистое закрытие через `worker_->Detach()`. Быстрые пути компилятора добавляют развёрнутые быстрые циклы, многооператорные быстрые функции, leaf inlining (`int_expr_inlinable`), прямые условные переходы и регистровый проход для горячих локальных переменных цикла.

Базовая линия релиза 0.8.1 сохранена в датированных разделах ниже. На ней Windows SaveDocument byte-roundtrip acceptance прошёл 27/27; resource smoke на 60/120/300 секундах прошёл с 32 документами и всеми четырьмя типами задач; пользователь подтвердил успешное завершение двухчасового (7 200 секунд) Windows resource soak (PASS по подтверждению пользователя; raw CSV/verdict и финальные хэши GUI/worker здесь независимо не перепроверялись). Пользователь также подтвердил реальный mixed-DPI сценарий Windows на базе 0.8.1; отдельная live-проверка двух мониторов подтвердила перемещение окна, сохранение floating pane, миграцию layout и восстановление из-за пределов экрана. Linux CTest прошёл 14/14 2026-12-12 (до изменений 13-29 декабря); сборка Linux wxWidgets GUI + Rust worker и native shell install проверены на Ubuntu 24.04 с системным wxWidgets 3.2.4. Flatpak payload tests прошли 6/6, sandbox CLI `version`, `doctor`, `check` и `run` прошли на базе 0.8.1; интерактивный Flatpak GUI/display/portal acceptance и Flathub publication не заявляются.

Решение владельца от 2026-12-29: остаточный риск CVE-2026-90801 закрыт как blocker релиза 0.8.2 в результате принятия остаточного риска строго для поддерживаемого compiler-generated COFF workflow (это не исправление upstream и не подтверждение безопасности произвольного ELF input). Live DPI, soak на 7 200 секунд и Linux CTest после декабрьских изменений отмечены PASS по подтверждению пользователя; сырые артефакты в этом проходе независимо не перепроверялись. Live ENOSPC retry acceptance прошёл на Ubuntu 24.04 побайтно (8 322 байта); pristine-VM run остаётся исключённым как невыполнимый и не отмечен PASS. Keyboard-only Quick Open test прошёл: `tests/wx_gui_quick_open_keyboard.py` проверил Ctrl+P, фокус и фильтр поиска, Down/Up, Enter и Esc на поставляемом Windows GUI.

Проблемы в реализации worker исправлены и проверены на нативной Windows. Активные snapshot-задачи удерживают shared per-user cross-process lifecycle lock; очистка требует nonblocking exclusive lock и затрагивает только новый префикс `rbl-snapshot-safe-*.rbl`, который не совпадает с фильтром старых worker. Старые `source-*.rbl` snapshots не удаляются, поскольку worker из предыдущих сборок не участвуют в протоколе блокировки. Native Windows worker test harness прошёл 33/33, включая реальный двухпроцессный test конкуренции `LockFileEx`. Для output backpressure worker считает отброшенные кадры и UTF-8 bytes и отправляет одно request-scoped событие `output_truncated` перед `Finished`; GUI отображает эти значения. Нативный Windows stress test подтвердил баланс 2 220 032 доставленных + 59 279 968 учтённых отброшенных байтов для потока 61 500 000 байт; следующая задача доставила весь свой поток. Единый NDJSON test initialize/start/output/stdin/cancel/finished/shutdown/bye прошёл на Windows. Нативный wxWidgets GUI пересобран, installed GUI-worker startup test прошёл. `RBLStudio.cmd` и `RBLStudio.vbs` прошли проверку передачи Unicode-пути с пробелами и штатного закрытия; VBS launcher исправлен — прежний hidden window style скрывал само IDE-окно. CTest прошёл 16/16, `tests/test_wx_worker_lifecycle.py` — 22/22. `tests/wx_gui_output_truncation.py` прошёл на установленной GUI и проверил видимое предупреждение, фильтрацию по request_id, точные счётчики потерь и отсутствие ложного предупреждения для следующей задачи. Pristine-VM acceptance исключён как невыполнимый и не отмечен PASS. SaveDocument теперь копирует UTF-8 bytes непосредственно из owning `GetTextRaw()` Scintilla buffer вместо использования временного `wxString` из `GetText().ToUTF8()`, чей backing buffer мог быть уже уничтожен до копирования. File watching в сборке MSYS2 wxWidgets недоступен (`wx/fs_watcher.h` отсутствует, `wxUSE_FILESYSTEM_WATCHER=0`); поставляемый fallback — пересканирование при сворачивании/раскрытии.

Модель GitHub release — tagged repository source tree. ZIP/portable archive, binary asset и отдельно собранный corresponding-source archive не являются release deliverables или publication gates. Third-party notices и provenance inventories присутствуют, но этот отчёт не является формальным юридическим разрешением на распространение bundled binaries. Binutils 2.47-4 остаётся без upstream-патча; CVE-2026-90801 больше не блокирует 0.8.2 в принятом owner scope (только compiler-generated COFF; это не upstream fix). MSYS2 продолжает перечислять CVE для 2.47-5, а Debian указывает 2.47.50.20261212-1 как unfixed; Windows `ReplaceFileW` destination-leaf race задокументирован для 0.9; POSIX existing-target save работает fail-closed, если atomic exchange недоступен. Датированные checkpoints 0.8.0 ниже сохранены как исторические свидетельства и не заменяют текущий статус 0.8.2.

## Архитектура


- Основной UI реализован на C++20 + wxWidgets 3.2 + `wxStyledTextCtrl`/Scintilla в `rbl-ide/wx-ui/`; отдельный Rust `rbl-studio-worker` запускает backend-задачи.
- У RBL Studio один desktop frontend. Cargo workspace собирает только `rbl-studio-worker`; альтернативного GUI binary или launcher fallback нет.
- Python/Tkinter GUI удалён. `tools/rbltool.py` остаётся backend-драйвером компилятора и не отвечает за отображение интерфейса.
- В Cargo dependency scan ранее не обнаруживались Wry/WebView/CEF/Chromium/Electron/WebKit engine packages. Внешние ссылки могут открываться системным браузером; это не встраивает браузерный движок.
- IDE поддерживает обычные текстовые файлы независимо от расширения. Компиляторные операции ограничены `.rbl` и дополнительно проверяются на границе backend.
- Проектное дерево, поиск, вывод процессов, вкладки и история редактора имеют программные ограничения. Эти ограничения не являются жёсткой квотой allocator/OS для всего процесса.

## Исторические сведения о переходе и приёмке 0.8.0

### Начальный snapshot перехода на нативный интерфейс (2026-11-09; исторический)

Этот snapshot фиксирует базовую точку нативного wxWidgets frontend от 2026-11-09, который теперь является единственным launcher/install target. Он предоставляет Run/Build/Check/ASM/Tests/Benchmarks/Doctor, потоковый stdin/EOF/cancel, вкладки и проектное дерево, UTF-8/BOM и UTF-16 LE/BE, поиск/замену, Find in Files, список Problems с переходом к позиции, настройки редактора, командную палитру и quick reference. Обход поиска ограничен по числу entries/bytes/results; дерево не следует по symlink. Worker использует ограниченный NDJSON протокол и повторно использует `rbl-ide/worker/process.rs`.

Начальная проверка на тот момент: Windows UCRT64 и Linux/WSL CMake Release сборки; worker unit tests (20 Windows / 21 Linux), Clippy `-D warnings`, интерактивный smoke `unit_converter.rbl` с двумя `input()` на обеих платформах. Один Windows idle sample: GUI ~30.5 MiB Working Set + worker ~9.8 MiB. Это историческая базовая точка, а не текущая приёмка; актуальные проверки и остаточные gaps приведены ниже. Подробности и команды сборки находятся в [`rbl-ide/wx-ui/README.md`](../../../rbl-ide/wx-ui/README.md).

## Независимые аудиты

Независимые read-only аудиты охватили layout/порядок панелей, редактор/folding/scrolling и lifecycle процессов/stdin. По итогам исправлен порядок нижних панелей (строка состояния теперь у нижней границы окна), Project стал ограниченно изменяемым по ширине, ID прокрутки редактора привязан к странице документа, исправлен расчёт направляющих и добавлена явная команда EOF для stdin. Новый process-level тест запускает `examples/utilities/unit_converter.rbl`, дожидается обоих flushed prompts, отправляет `1` и `10` и проверяет форматированный результат конвертации. EOF проверяется отдельным тестом дочернего процесса. Ранее подтверждённые проблемы с перехватом горячих клавиш, дублирующим Save As, позицией курсора после Replace All, фоновым обходом/ограничениями поиска, ошибками файловой системы, статусом ошибок чтения потоков и порядком запуска Windows Job Object также остаются покрыты regression-тестами.

Известное ограничение редактора: folding по-прежнему использует ограниченный лексический сканер, а не AST компилятора. Пока свёрнут хотя бы один блок, проекция read-only; щелчок в область кода раскрывает блоки текущей страницы перед редактированием. Это защищает исходные координаты от повреждения, но пока не эквивалентно редактору с source-aware display map. Сообщённая полоса около 30 px количественно согласуется с зарезервированным 18-point RBL gutter для маркеров folding при отключённых номерах строк; точное положение на экране всё ещё требует GUI-подтверждения.

При интеграции каждый finding должен содержать файл и строки, воспроизводимое доказательство, severity, минимальное исправление и результат повторного теста. Предположения и UX-пожелания не должны маркироваться как подтверждённые дефекты.

## Исторический инженерный checklist

Шесть пунктов checklist ниже были сформулированы на раннем этапе аудита в
ноябре 2026 года, до фиксации окончательного scope 0.8.2 и решений владельца.
Это исторический контекст аудита, а не актуальные release gates. Старый общий
вывод **NOT RELEASE-READY** заменён статусом от 2026-12-29 в начале этого
отчёта и в `RELEASE_MANIFEST.txt`: READY WITH DISCLOSED LIMITATIONS для
публикации tagged repository source tree. В частности, pristine-VM acceptance
исключён как невыполнимый; приёмка установки на чистой машине и юридическая
сертификация не заявляются; публикация требует отдельного разрешения на
commit/tag/push/release.

## Связанные документы

- [Руководство RBL Studio](../how-to/ide.md)
- [Измерения памяти и CPU](../../../benchmarks/IDE_RESOURCE_USAGE.md)
- [Release notes](../release-notes.md)
- [Manifest](../../../RELEASE_MANIFEST.txt)

## Native wxWidgets IDE — основной frontend (с 2026-11-09)

Этот раздел относится к реализации `rbl-ide/wx-ui/` на wxWidgets 3.2 и
`wxStyledTextCtrl`/Scintilla с Rust worker — единственному desktop frontend
RBL Studio начиная с 0.8.2. Текущий справочник по ресурсам —
`benchmarks/IDE_RESOURCE_USAGE.md`.

Подтверждено последней проверкой (2026-12-29 для 0.8.2):

- Windows UCRT64/MinGW CMake build прошёл; Windows CTest — 16/16.
- Полный Windows `python rbl.py test` прошёл: 64/64 прямых regression cases RBL
  и 63/63 compiler diagnostics, а также Runtime ABI, SysV call alignment, GC
  pressure, stdin и streaming проверки. `tests/check_corpus.py` прошёл 131
  исходник (124 positive, 124 assembled, 7 ожидаемых rejects; 60 примеров и 71 compiler-test исходник).
- Native Windows GNU worker `cargo test` прошёл 33/33, включая межпроцессную
  конкуренцию LockFileEx; Windows GNU Clippy `-D warnings` прошёл без замечаний.
- wx visual consistency — 47/47, DPI static checks — 12/12, theme smoke — 6/6
  по RBL Dark, RBL Light, Nord, Monokai, High Contrast и System, close probes —
  6/6 с чистым выходом (idle, saved file, unsaved discard, diagnostics, active
  task cancel и deferred Find in Files).
- Find in Files, навигация по диагностике, console stdin (Enter — строка,
  Ctrl+D — EOF), защищённые диапазоны вывода, опции Find/Replace (Whole word,
  Regex, In-selection), миграция настроек, диспетчеризация задач, cancel/stop и
  file roundtrip проверки проходили в более ранних/текущих логах. Последние
  проверки installed GUI для запуска worker и отображения output-truncation
  приведены в release manifest; приёмка ограничена явно перечисленными там
  сценариями, а не всеми мыслимыми комбинациями взаимодействия.
- Базовые пункты, записанные ранее: Linux/WSL worker 32/32 тестов и Clippy
  `-D warnings` прошли 2026-12-12; Linux CTest — 14/14 на 2026-12-12 (до
  изменений 13-29 декабря); Windows worker 22/22 и Linux worker 23/23 прошли
  на базе 2026-11-09; одно post-load измерение с раскрытым project tree дало
  около 86.9 MiB Working Set GUI и 10.0 MiB worker. Это исторические базовые
  цифры, не текущие peak-профили.

Текущий набор тестов Windows GNU Rust worker проходит 33/33 на 2026-12-29;
прежние значения 22/22 Windows и 23/23 Linux являются историческими записями
базовой линии, а прежняя проблема relink под MSVC-профилем историческая.
Оставшиеся инженерные ограничения: непрерывный compiler/search stress сверх
зафиксированных нагрузок, профили больших diagnostics, filesystem
permission/error edge cases и cross-platform check-to-replace TOCTOU boundary.
Live mixed-DPI acceptance и resource soak на 7 200 секунд отмечены PASS по
подтверждению владельца; pristine-VM acceptance исключён как невыполнимый.
Бюджет 512 MiB прошёл измеренные нагрузки, включая 200.5 s sample, 10 000
search results и directory-heavy tree expansion, но не является жёсткой
allocator quota или доказательством для любого workload. Эти ограничения
раскрыты и не блокируют предусмотренную публикацию source tree. wx frontend
выбирается основными repository launchers и user-scope installers. Commit,
push, tag и GitHub publication ещё не выполнялись.

Последний visual pass добавил компактный toolbar с группами File/Run/Tools,
иконки дерева проекта и Problems/Console/Search, отдельную RBL-иконку,
собственный значок приложения и нарисованные glyphs папок/файлов, согласованную
тёмную палитру, активные вкладки, статус проекта/задачи/позиции курсора и
автоматическое восстановление старого AUI layout без нового toolbar.

Для референса непосредственно на Windows был запущен PyCharm Community Edition
2024.3 с этим репозиторием; снимок окна сохранён как
`build/wx-ui-win/reference-pycharm.png`. Новое окно wx IDE снято и просмотрено
(`build/wx-ui-win/ide-final-visual.png`). После первого скриншота исправлены
светлая полоса toolbar, цвет текста консоли и отображение тире в stdin hint.

Проведена реальная GUI-проверка: через Open открыт
`examples/utilities/unit_converter.rbl`, через toolbar запущен Run, в GUI stdin
отправлены `1` и `10`; консоль показала `10.000 km = 6.214 mi`, процесс завершился
с кодом 0, статус стал Finished (`build/wx-ui-win/ide-run-complete.png`). Через
GUI также вызван Check; для корректной программы Problems остался пустым
(`build/wx-ui-win/ide-check-pass.png`). Windows и Linux builds после изменений
темы и иконок прошли.

## Дополнительная проверка wx frontend — 2026-11-10

wxWidgets frontend является единственным launcher/install path и единственным
desktop frontend в дереве исходников. Последние изменения wx-кода:

- Перед `SetText` режим новых переводов строк Scintilla выбирается по первому
  найденному CRLF/CR/LF исходного файла. Обработчик автоотступа также принимает
  CR-only newline. Windows UCRT64 и WSL CMake builds прошли после этих двух
  изменений. Точная побайтовая GUI-приёмка round-trip ещё не выполнена; нельзя
  считать все encoding/EOL случаи прошедшими.
- При закрытии IDE во время Find in Files теперь запрашивается отмена, а
  окончательное закрытие откладывается до обработки search completion event.
  Это убирает обычный сценарий блокировки окна на unbounded join в destructor.
  Реальный GUI-тест закрытия во время поиска ещё нужен; системный файловый
  вызов, заблокированный ОС, всё ещё может задержать завершение.
- Windows `python rbl.py test` завершился с кодом 0: 61 direct ASM tests, 63
  diagnostics tests, Runtime ABI/call alignment, GC/string I/O pressure,
  streaming и toolchain/build-cache checks. Два developer-only native C probes
  пропущены, поскольку в минимальном Windows bundle отсутствуют GCC
  `cc1`/headers.
- Windows corpus check завершился с кодом 0 (121 candidate, 114 positive
  assembled, 7 expected rejects). Documentation checker завершился с кодом 0
  (66 Markdown, 474 links, без missing targets/fragments). `git diff --check`
  также завершился с кодом 0.
- WSL пересобрал wx CMake target после close-during-search patch; после
  последнего worker stream-reader fix прошли `cargo fmt -- --check`, 23/23
  worker tests, Clippy `-D warnings`, stdin/EOF smoke и backpressure integration.
- Windows UCRT64 и Ubuntu 24.04/WSL wx CMake targets пересобраны после
  последнего Save revalidation patch.
- `tools/build_wx_ide.ps1` теперь закрепляет поиск GCC assembler/linker за
  signature-verified Binutils 2.47-4 из репозитория через `COMPILER_PATH` и
  завершается с ошибкой, если `gcc -print-prog-name` выбирает другой инструмент.
  Для каждого build directory создаётся отдельный Cargo target directory, чтобы
  worker действительно перелинковывался с этой настройкой. GCC compile/link smoke прошёл.
- Windows GNU worker build и 22/22 unit tests прошли; Windows stdin/EOF smoke
  и backpressure integration также прошли на пересобранном worker.

Историческая попытка автоматизации Save/Save As через системный файловый диалог
была inconclusive и не засчитывалась. Она superseded последующим тестом ниже;
её статус не описывает текущую приёмку.

Позднее отдельный реальный GUI-тест `python tests/wx_gui_file_roundtrip.py`
прошёл 21/21. Он проверил Save и Save As для новых и существующих документов;
точные байты UTF-8 LF/CRLF/CR, UTF-8 BOM, UTF-16 LE/BE, смешанных EOL,
Cyrillic/non-BMP текста и Cyrillic filenames; сохранение изменённого буфера;
решения для external modification/deletion; dirty tab/window close Cancel/No/Yes;
и отклонение обоих malformed surrogate fixtures без изменения исходных байтов.

Независимый read-only аудит wx frontend (worker-19) дополнительно выявил:

- MEDIUM (mitigated, not eliminated): Save повторно хэширует destination после
  flush/close временного файла и повторно спрашивает подтверждение, если файл
  изменился после первой проверки. POSIX Save закрепляет родительский каталог и
  использует descriptor-relative operations на протяжении транзакции. На Linux
  с RENAME_EXCHANGE временный файл атомарно меняется местами с destination;
  displaced identity и bytes проверяются, при несовпадении выполняется обратный
  exchange. На DrvFS и других filesystems без exchange сохранение существующего
  target завершается fail-closed с operation_not_supported; unconditional
  renameat fallback удалён. Первое сохранение использует exclusive linkat.
  DrvFS может отклонять relative operations через pinned directory FD после
  rename родительского каталога; такие операции fail-closed. Windows удерживает
  no-delete handles для parent chain, но destination leaf может измениться до
  path-based ReplaceFileW. Backup и identity checks сохраняют displaced object
  при несовпадении, но не дают compare-and-swap. Recovery artifacts повторно
  открываются с reparse-point handles, проверяются по file ID и очищаются по
  handle, а не через повторный pathname lookup.
- POSIX metadata: `fchown` сохраняет owner/group, `fchmod` — mode bits, включая
  special bits. Linux копирует access ACL и поддерживаемые xattrs; унаследованная
  destination-only access ACL удаляется. `security.*`/`trusted.*` намеренно не
  копируются и вызывают warning; на non-Linux POSIX ACL/xattr preservation
  недоступно и также показывается warning. Windows `ReplaceFileW` по документам
  сохраняет существующую DACL и named streams, но owner/group и SACL не проверены.
- Атомарная замена одного имени multiply hard-linked файла разрывает набор
  hardlinks: новые байты получает только выбранный pathname, остальные имена
  сохраняют прежние байты. Save теперь показывает предупреждение с default No.
- Временный файл создаётся эксклюзивно (`CREATE_NEW` на Windows, `O_EXCL` на
  POSIX), а не старым неэксклюзивным `ofstream`. POSIX open использует
  `O_NONBLOCK`, чтобы raced FIFO не мог заблокировать GUI до проверки типа.
- POSIX Save синхронизирует тот же закреплённый directory FD до replacement
  (чтобы recovery links стали durable), после replacement до cleanup и ещё раз
  после cleanup. Ошибка первого fsync отменяет сохранение; ошибка post-replace
  sync оставляет recovery links. Остаётся только финальная гонка конечного leaf.
- Учёт undo budget суммирует длины edit events, а не измеряет реальное
  выделение памяти Scintilla для истории. Порог очищает историю консервативно,
  но не является точным лимитом retained allocation.
- POSIX Find in Files работает от pinned directory FD через `fdopendir`/`readdir`,
  `fstatat(AT_SYMLINK_NOFOLLOW)` и `openat`; identity файла переносится в search
  result и проверяется повторно при открытии. Security tests — 4/4. POSIX Project
  Tree использует один shared root FD, relative component walks и expected
  identities (12/12); Save dirfd tests — 4/4. POSIX metadata harness прошёл все
  16 именованных сценариев.
- Diagnostics разбираются только из worker events с `stderr=true`. При выходе
  worker без `finished` уже полученный diagnostic stream финализируется; GUI
  acceptance на 10 000 строк и аварийный выход ожидает запуска на новой Windows-сборке.

Изменение search-close снижает риск блокировки при обычном закрытии окна, но
не доказывает отмену блокирующего системного filesystem read.

Последний независимый read-only аудит worker/backend (worker-17) признал
согласованными по исходнику high-water pause/resume очереди вывода, bounded
writer batching, немедленный flush control events, очистку snapshot и порядок
Finished. Игнорирование ошибки отправки последнего неполного UTF-8 фрагмента
исправлено в `rbl-ide/worker/process.rs` и покрыто тестом
`output_reader_reports_disconnected_receiver_for_final_utf8_fragment`.
Текущие WSL worker tests: 23/23; Windows GNU worker tests: 22/22 (один
platform-specific тест отсутствует). Windows и WSL stdin/EOF smoke и
backpressure integration на 6.1 MB вывода прошли.

Оставшиеся backend lifecycle риски по этому аудиту:

- MEDIUM Unix: при аварийном panic/crash/SIGKILL worker обычная очистка process
  group не выполняется, и прямой дочерний процесс может остаться orphan. Нет
  Linux parent-death signal или process-group RAII guard.
- LOW/MEDIUM Unix: потомок, вызвавший `setsid()` и сохранивший stdout/stderr,
  может выйти из исходной process group. Join reader threads тогда способен
  зависнуть и задержать `Finished`/shutdown.
- LOW protocol semantics: повторный `stdin_eof` и корректный `cancel` не имеют
  индивидуального acknowledgement; это должно оставаться явно fire-and-forget
  поведением протокола.

Первый отчёт worker-20 описывал устаревший snapshot coordinator. Повторная
проверка актуального rbl-ide/worker/rbl-studio-worker.rs и свежая Linux-сборка подтвердили,
что обычный shutdown дренирует pending output и отправляет bye через тот же FIFO
channel. Shutdown-order test прошёл: 385 output events, Finished перед bye, exit 0.

Второй проход выявил отдельный P2 edge с потерей control events: process-event
intake останавливался на output high-water mark, но protocol-request intake
продолжался и мог занять восемь зарезервированных слотов. Исправлено: coordinator
применяет одинаковый high-water gate к request_rx и event_rx, создавая bounded
backpressure на stdin до расходования резерва. Добавлен unit test; все 27 текущих
worker unit tests проходят. Новый integration test с 10 000 protocol frames и
приостановленным stdout сохранил все protocol_error responses, отправил bye
последним и завершился с exit 0.

Если parent навсегда прекращает читать stdout, доставка всё ещё не гарантируется:
после ограниченных 100 ms send и 250 ms ожидания writer использует описанный
abandonment path. Это bounded transport-failure policy, а не обычная FIFO
ошибка порядка. Остальные backend caveats: очистка Unix process group при
аварийном завершении worker, потомки с setsid(), fire-and-forget семантика
stdin_eof/cancel и очень узкая PGID reuse race после reap.

Измерения wx вынесены отдельно в
[`benchmarks/IDE_RESOURCE_USAGE.md`](../../../benchmarks/IDE_RESOURCE_USAGE.md).
Ранний запуск 200.4 s теперь исторический. Позднее выполнен 319.5 s run на GUI
hash `3735FC7C08608E464DD0313C586BE82E7C39F0625AA6826A66C1E2E61F501AE2`:
32 документа / 64 MiB, Scintilla append/undo/redo, реальный Tests task и закрытие
вкладок. На 313 process-tree samples peak Working Set / Private Bytes дерева
составили 257.2 / 191.1 MiB; GUI-only peaks — 192.2 / 169.9 MiB. Итог после
закрытия вкладок — 57.6 / 17.7 MiB. Измеренный сценарий остался ниже 512 MiB,
но дочерние процессы Tests были активны только небольшую часть времени; это не
непрерывный compiler stress и не worst-case allocator bound.

Последние GUI/worker hashes:
`F84AEE828DD9E9F5A782C46623BF6B32E21FDBF06CA9D88FE763DA6F7E5665CB` и
`05B144E3AF0FE31D2D7E9696DED305F0AA9E1B7443D6BA642F84EDDE504790AE`. На них
выполнен sustained sample 319.9 s / 313 samples: peak Working Set / Private
Bytes дерева процессов — 263.0 / 192.4 MiB, mean Working Set 205.5 MiB, после
закрытия вкладок — 57.9 / 16.2 MiB.

Отдельный project-tree stress раскрыл 34 × 1 500 файлов до ровно 50 000 узлов,
не превысив глобальный предел. Peak памяти дерева процессов составил 276.3
MiB RSS / 224.7 MiB USS. Отдельная проверка каталога из 1 501 элемента подтвердила
лимит 1 500 элементов плюс marker усечения.

Миграция числовых настроек из legacy `settings.json` больше не использует
исключения `std::stof`/`std::stoi` для чрезмерно больших значений: integer
prefix разбирается через `std::from_chars`, а out-of-range значения оставляют
безопасные defaults. GUI-тест в изолированном профиле прошёл 4/4 для корректных,
слишком больших, отрицательных значений и malformed JSON. Второй запуск GUI
подтвердил загрузку сохранённых значений в настоящем Editor Settings dialog.
Переменная `RBL_STUDIO_CONFIG_DIR` задаёт отдельный конфигурационный каталог для
portable deployment и изолированных тестов.

### GUI-приёмка — дополнительный прогон 2026-11-10

- Save/Save As и файловые round-trip: 21/21 PASS, включая UTF-8/BOM/UTF-16,
  LF/CRLF/CR/mixed EOL, external modification/deletion, dirty-close и malformed
  surrogate rejection.
- Граница размера файла: 2/2 PASS; ровно 16 MiB открывается, 16 MiB + 1 byte
  отклоняется настоящим warning dialog без закрытия IDE.
- Навигация диагностики: сохранённый файл, unsaved snapshot и безопасная
  активация устаревшей диагностики после закрытия вкладки прошли.
- Find in Files: позиции CR-only/CRLF/LF прошли 3/3; отмена, повторный запуск и
  закрытие IDE во время поиска прошли GUI-проверку. Stress на 12 000 hits
  ограничен 10 000 результатами и выводится batch-ами по 50 строк. Последний
  изолированный прогон: 3.72 s, peak 76.9 MiB RSS / 29.2 MiB USS, UI ping 92.0 ms.
  В комбинированном batch под параллельной нагрузкой однажды сработал timeout
  1 s; изолированный повтор прошёл.
- GUI Stop отключает stdin/Send/EOF сразу после отмены; два последовательных Run
  отменены с exit 130. Отдельный GUI-тест подтвердил FIFO: строка, отправленная
  непосредственно перед EOF, дошла до дочернего процесса до закрытия stdin.
- Worker shutdown: при искусственно заполненном stdout pipe принятые события
  были доставлены, `finished` пришёл раньше `bye` на Windows и WSL.
- Восстановление workspace запускает ровно один worker. GUI-команды Check,
  Build, Run и Tests завершились статусом `Finished` (4/4). Отдельный process-
  level тест подтвердил запуск реального `python.exe .../tests/run_tests.py`
  дочернего процесса командой Tests (ID 6020) и успешный `Finished`.
- Project tree: подтверждены предел 1 500 элементов на каталог и 50 000 узлов
  глобально. Find in Files ограничен 100 000 записями, 128 MiB, 2 MiB на файл,
  10 000 результатов и глубиной 32.
- Directory-heavy tree stress: 35 × 1 500 подкаталогов достигли 49 999 узлов;
  lazy `...` placeholders учитываются как отдельные узлы. Peak RSS — 88.5 MiB.
- Windows `python rbl.py test`: exit 0 (61 direct ASM, 63 diagnostics и проверки
  ABI, GC, I/O, streaming, manifest/cache); corpus: 121 candidate, 114 positive,
  7 expected negative; документация: 66 Markdown / 474 links. WSL wx build,
  worker 23/23, fmt, Clippy, stdin/EOF и backpressure прошли.

Новый worker audit обнаружил и помог закрыть shutdown ordering bug: раньше
worker мог выйти до отправки `pending_output` или пропустить `finished` перед
`bye`. Остаются ограничения: 2-секундный backpressure failsafe намеренно
прерывает worker при длительно заблокированном stdout; 8 control slots — конечный
резерв, не безлимитный при flood запросов; на Unix остаётся очень узкая гонка
повторного использования PGID после reap.

В follow-up от 2026-11-10 закрыты несколько точечных acceptance items:

- Save/Save As round-trip: 27/27, включая UTF-8/BOM/UTF-16, LF/CRLF/CR,
  отказ и повтор после read-only, внешнее удаление, подтверждение перезаписи и
  повторные внешние записи во время модального conflict prompt, а также
  предупреждение/отказ/подтверждение для hard-linked destination.
- POSIX metadata harness: PASS для permission bits, owner/group, user xattrs,
  копирования явной ACL, удаления унаследованной default ACL, hard-link count,
  отказа при symlink, FIFO без блокировки, статической подмены пути и
  same-directory backup/recovery hard-links. Это не доказывает полностью
  атомарный compare-and-swap.
- Diagnostics: cap 10 000 строк и сортировка PASS; в synthetic scale test
  измерены UI ping 14 мс и process-tree RSS 66,4 MiB. Oversized-line discard,
  навигация и stale invalidation при редактировании до первого diagnostic PASS.
- Find in Files: EOL 3/3, обработка недоступных каталогов, ограничение глубины,
  отказ следовать directory symlink/junction и external-junction containment
  PASS. Создание file symlink — INCONCLUSIVE из-за ограничений host policy.
- Актуальные Windows GNU Release и Linux/WSL Release сборки завершились с exit 0.

Восстановленный `wx-resource-soak-20261110-070042.csv` содержит 313 samples за
примерно 321 секунду. Peak process-tree Working Set / Private Bytes составили
261,8 / 192,2 MiB; UI ping p95/p99/max — 0,1 / 0,3 / 106,9 мс. Для этого sample
прошли пороги 512 MiB и 500 мс, но он не длился запрошенные два часа. Acceptance
script после этого усилен: теперь он должен завершаться ошибкой при раннем
выходе или недостаточной длительности и собирать process handles вместе с
GDI/USER objects. Позднее усиленная попытка 7 200 секунд завершилась досрочно после task #45 без CSV.

Smoke-test исправленного script на 60 секунд (`wx-resource-soak-20261110-080424.csv`)
завершился с 80 samples за 60,5 секунды. Peak Working Set / Private Bytes —
265,2 / 193,4 MiB; peak process-tree handles — 1 218; peak GDI/USER objects —
355 / 110; UI ping p95/p99/max — 0,1 / 0,4 / 109,7 мс. `DURATION=PASS`; это
подтверждает новые метрики и duration guard, но не заменяет многочасовой leak test.

Остаётся NOT TESTED: DPI 125/150/200%, завершённый многочасовой GUI/worker leak
soak, длительный compiler/search stress с реальными дочерними процессами и
интерактивная Linux GUI-приёмка. Вторая усиленная попытка 7 200 секунд
завершилась досрочно после task #45 без CSV. Следующий запуск на 480 секунд с
усиленным harness завершился с кодом 1 после начального dispatch Run Tests и
не создал CSV/verdict. PASS для длительного soak текущего RC не заявляется.

POSIX existing-target Save завершается fail-closed без RENAME_EXCHANGE;
unconditional renameat fallback удалён. Это намеренное ограничение доступности,
а не дефект безопасности: первое сохранение использует exclusive linkat, а
перезапись существующего файла требует поддержки exchange реальной файловой
системой. Исправлена отдельная гонка с подменой destination symlink: новый
`QueryEntryIdentityAt` получает inode через
`fstatat(AT_SYMLINK_NOFOLLOW)`, после чего rollback разрешён только при
совпадении идентичности обеих записей. Linux C++ integration test проверяет
этот сценарий. Windows сохраняет path-based ReplaceFileW leaf race: recovery
артефакты сохраняют вытесненный объект, но Win32 API не предоставляет
destination-identity compare-and-swap. LOW orphan-temp cleanup edge исправлен
удалением точного открытого handle до закрытия; если cleanup не удаётся,
путь остатка сообщается пользователю.

20 exact-version source archives для compiler toolchain и wx/runtime dependency
closure собраны и signature-verified; upstream hashes и Git source commits
проверены. Rust worker dependency closure отдельно описан как 28 активных
default-feature crates; Cargo workspace собирает только `rbl-studio-worker` и не имеет отдельного GUI dependency graph. Полный worker source bundle:
`build/source-material/RBL-0.8.0-Rust-Worker-Source-Materials-20261114-release-recheck-r4.tar.zst`
(8 255 104 bytes; SHA-256 `0ddd19ba6b4c049fcbef95d32462f6f8b9ebf5788a9077f389c5a1c53ec4340c`).
Оба build scripts копируют его в `source/Rust-worker-source.tar.zst`; оба installers
требуют архив, проверяют SHA-256 и сохраняют его в установленном приложении.
Существующие RC-каталоги созданы до этого изменения и должны быть пересобраны.

Отдельный Windows MSYS2/wx corresponding-source bundle:
`build/source-material/RBL-0.8.0-Windows-Source-Materials-20261111-final-reviewed.tar.zst`
(331 187 540 bytes; SHA-256 `2ca37857afbda2d34d67379b5c12a02ca10f07e12d6d8df2423e00addb708066`).
Он остаётся локальным и не входит в runtime/installer payload. При создании все
четыре встроенных audit snapshots совпадали с live-файлами. После Gate G live
`SOURCE_ARCHIVE_AUDIT.md` получил исправленную ссылку на индекс безопасности MSYS2;
замороженный архив сохраняет старый URL, поэтому один из четырёх snapshots теперь
отличается. Checksums и GPG signatures остаются валидными, но перед публичной
раздачей требуется пересобрать и повторно проверить новую final-reviewed revision.
Embedded Rust notice не содержит live-only строку с именем и SHA-256 собственного
архива, чтобы избежать circular self-digest; 60 скопированных upstream license/notice
files остаются byte-identical.
Юридическая проверка способа распространения исходников или written offer не
завершена; архив не загружен в GitHub Release.

Bundled Binutils обновлён до подписанного MSYS2 2.47-4. Shipped linker формирует
PE/COFF (i386pep/i386pe), readelf не входит в bundle, но BFD input target vector
также распознаёт ELF objects. Source-level review точного подписанного archive
подтвердил достижимость `cache_bwrite` при обычной записи PE output через
foreign-section path в COFF final-link. Default RBL build линкует
compiler-generated COFF objects и не принимает произвольные object inputs и не
передаёт `--gc-sections -w`; это сужает exposure, но не доказывает, что уязвимое
условие чтения за границами буфера недостижимо. CVE-2026-90801 остаётся unresolved и
release-blocking; это не заявление об upstream fix.

**Исторический статус на checkpoint 2026-11-11: ENGINEERING TESTS PASS / GUI
ACCEPTANCE SUBSTANTIAL WITH REMAINING GAPS / RELEASE BLOCKED.** В ходе той
проверки новый commit, push или tag не создавался; существующий tag `v0.8.0`
оставался на HEAD, публикация релиза на тот момент не выполнялась.

## Исторический checkpoint приёмки — 2026-11-11

Текущие Windows результаты: SaveDocument 27/27; resource smoke 60/120/300 секунд
на path-backed `resource-task.rbl`, 32 документа, все четыре task types, штатный
GUI/worker shutdown. 300 секунд: 316 samples, 84 task cycles, Working Set peak
282.7 MiB, Private Bytes peak 208.0 MiB, handles 1,243, GDI/USER 441/132,
UI ping max 0.9 ms.

7200-секундный запуск завершился до sampling из-за отсутствия notebook focus;
повторного запуска не было по прямой просьбе пользователя. Live DPI, Linux
interactive desktop и оставшиеся ручные GUI workflows не выполнены. Gate D —
PARTIAL. Windows orphan-temp edge исправлен удалением по открытому handle;
`ReplaceFileW` leaf race и CVE-2026-90801 остаются release blockers.
