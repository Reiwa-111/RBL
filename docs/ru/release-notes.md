# RBL 0.8.2 / 0.8.1 / 0.8.0 — заметки о релизе

Последняя проверка: 2026-12-29

## RBL 0.8.2 — опубликованный релиз (2026-12-29)

RBL Studio 0.8.2 опубликован 2026-12-29 как [`v0.8.2`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.2)
из tagged repository source tree. Это крупная переработка IDE на базе 0.8.1:
приложение сведено к одному нативному frontend, завершены ключевые сценарии
редактора и консоли, повышена надёжность Rust worker и добавлены оптимизации
быстрых путей компилятора. Технические ограничения перечислены ниже.

### Добавлено

- В Find/Replace добавлены режимы Whole word, Find Regex и In-selection;
  Esc закрывает панель поиска и возвращает фокус в редактор.
- Системная UI-тема System (следует теме ОС), всего шесть тем (RBL Dark,
  RBL Light, Nord, Monokai, High Contrast и System); переработана палитра
  High Contrast; компактный режим; направляющие блоков.
- Ввод stdin прямо в консоли: наберите строку у приглашения, Enter отправляет
  её, Ctrl+D отправляет EOF (отдельная полоса ввода и кнопки Send/EOF убраны).
  Напечатанный вывод и сообщения IDE — защищённые диапазоны; введённый текст
  незащищён и выделен акцентным цветом. На POSIX защищённые диапазоны — no-op.
- Одна умная кнопка Run/Stop, прижатая вправо в тулбаре; Check, Build, ASM,
  Tests и Bench перенесены в меню Run с сохранением горячих клавиш. Высота
  тулбара зафиксирована, нижняя статус-панель — фиксированная сгруппированная
  полоса 21 DIP (рабочая папка слева; состояние, позиция, кодировка и backend
  справа), активная вкладка подчёркнута акцентом, в Windows — нативные тёмные
  scrollbars.
- Поиск worker устойчив к устаревшему сохранённому пути: путь, переданный
  launcher'ом, имеет приоритет, чтобы GUI и worker оставались одной сборкой;
  иначе используется существующий сохранённый путь или worker рядом с GUI.
  Устаревшая настройка автоматически исправляется и сохраняется.
  `RBLStudio.cmd` сначала использует указатель последней успешной сборки,
  а при его отсутствии — runtime из `bin/`.
- При запуске worker удаляет устаревшие снимки `rbl-snapshot-safe-*.rbl`, только
  если блокировка жизненного цикла пользователя никем не удерживается. Старые
  снимки `source-*.rbl` не затрагиваются: предыдущие версии worker не используют
  этот протокол блокировки.
- 64-й прямой regression case `tests/cases/error_set_twice_in_helper.rbl`
  (повторный `set` в helper отклоняется с `already declared`).
- Быстрые пути компилятора в рабочем дереве: развёрнутые (rotated) быстрые
  циклы с `break`/`continue`, многооператорные быстрые функции, leaf-inlining
  подходящих одно-return целочисленных вызовов (`int_expr_inlinable`), прямые
  условные переходы, общие noreturn overflow traps, leaf-direct аргументы
  быстрых вызовов и регистровый проход для горячих локальных переменных цикла.
  См. `benchmarks/RESULTS.md` (2026-12-12).

### Изменено

- У RBL Studio один desktop frontend: нативное приложение C++20/wxWidgets 3.2 +
  Scintilla с Rust worker. Прежнее Rust-приложение удалено из дерева исходников
  вместе с Cargo-целью, опциональной feature и GUI-only зависимостями; launchers
  CMD/VBS/SH больше не принимают fallback-переменную. Cargo собирает только
  `rbl-studio-worker`; лицензионные notices и dependency inventory обновлены.
- `examples/game_of_life.rbl` восстановлен как корректный UTF-8; compiler corpus
  теперь 131 исходник (60 примеров и 71 compiler-test исходник), 124 ожидаемых
  positives и 7 ожидаемых rejects. Fixture с расширением `.RBL` для IDE project
  search намеренно исключён: это обычный текст, а не исходный код RBL.
- Заголовки версий, документация, лицензионные notices и release manifest
  приведены к 0.8.2; валидатор документации сообщает 104 Markdown-файла,
  517 относительных ссылок, 0 отсутствующих целей и 0 неверных фрагментов;
  иерархии заголовков EN/RU совпадают.

### Исправлено

- Устаревшие кадры worker от предыдущей задачи игнорируются по `request_id`,
  поэтому поздние события output/snapshot/stdin/finished не могут изменить
  состояние более новой задачи.
- «Переоткрыть закрытую вкладку» сохраняет запись, если файл не открывается;
  открытие уже открытой вкладки активирует её без перечитывания с диска
  (вызывающие с проверкой identity по-прежнему сверяются с метаданными на
  диске).
- Автопроверка, срок которой наступил во время выполнения задачи,
  перепланируется, а не отбрасывается, поэтому правки во время долгой задачи
  проверяются после её завершения.
- Список Problems очищается в начале каждой задачи, включая не-компиляторные.
- Find in Files больше не сообщает частичную последнюю строку после отмены.
- GUI читает stderr worker с тем же бюджетом на ход, что и stdout; миграция
  `settings.json` ограничивает размер читаемого файла.
- Сворачивание и повторное раскрытие папки проекта пересканирует её, поэтому
  внешние изменения видны без переоткрытия проекта.
- Исправлено обрезание артефактов вкладок; закрытие окна корректно отсоединяет
  worker (`worker_->Detach()`), устраняя падение при закрытии.
- Подписи тулбара читаемы в любой теме, нижняя статус-панель больше не плывёт
  и не обрезается.
- Запуск через `RBLStudio.cmd` больше не ломается из-за старого `WorkerPath`
  в `ui.ini`: используется worker текущей сборки, а устаревшая настройка
  автоматически исправляется.

### Проверка и оставшаяся приёмка

- `python rbl.py test`: PASS; 64/64 прямых regression cases RBL и 63/63
  compiler diagnostics. `python tests/check_corpus.py`: 131 исходник, 124
  positive, 124 assembled, 7 ожидаемых rejects, 0 ошибок.
- Windows CTest 16/16; native Windows worker `cargo test` 33/33, включая
  межпроцессный LockFileEx; Windows GNU Clippy `-D warnings`; DPI static checks
  12/12; wx visual consistency 47/47; theme
  smoke 6/6 (все шесть тем); close probes 6/6 с чистым выходом (idle, saved
  file, unsaved discard, diagnostics, active task cancel и deferred Find in
  Files).
- Дополнительные проверки 2026-12-29: worker `cargo test` в WSL Ubuntu 24.04
  прошёл 35/35, Clippy `-D warnings` прошёл; `tests/test_wx_worker_lifecycle.py`
  прошёл 22/22. Live Windows keyboard-only Quick Open прошёл
  (`tests/wx_gui_quick_open_keyboard.py`): Ctrl+P, поиск и фильтр, Down/Up,
  Enter для открытия и Esc для отмены.
- CVE-2026-90801 исключена из списка блокеров релиза 0.8.2 по решению владельца
  принять остаточный риск исключительно в рамках поддерживаемого сценария
  компиляции сгенерированных компилятором COFF-объектов. Это не исправление
  upstream-уязвимости и не подтверждение безопасности произвольных ELF-файлов:
  MSYS2 по-прежнему указывает CVE для Binutils 2.47-5, а Debian помечает пакет
  2.47.50.20261212-1 как неисправленный. Прохождение live DPI, двухчасового
  (7 200 секунд) resource soak и предыдущей проверки Linux CTest подтверждено
  пользователем. Linux CTest 15/15 и live-проверка повторного сохранения после
  ENOSPC независимо пройдены в этой серии проверок; повторная запись совпала
  побайтно (8 322 байта). Проверка в pristine VM исключена как недоступная и
  не отмечается как пройденная.
- Исправления worker: активные snapshot-задачи удерживают общую межпроцессную
  блокировку на уровне пользователя; очистка требует неблокирующей эксклюзивной
  блокировки и обрабатывает только новый префикс `rbl-snapshot-safe-*.rbl`.
  Старые снимки `source-*.rbl` намеренно не удаляются, поскольку предыдущие
  версии worker не участвуют в этом протоколе блокировки. Worker сообщает об
  отброшенном выводе одним событием `output_truncated` с `request_id` до события
  `Finished`; GUI проверяет идентификатор задачи и показывает количество
  потерянных кадров и байтов.
- Выполнена нативная Windows Release-сборка, после которой установленные GUI
  и worker заменены новыми EXE. Windows CTest прошёл 16/16, нативные тесты
  worker — 33/33, включая проверку межпроцессной блокировки LockFileEx.
  Проверки полного NDJSON lifecycle, backpressure/recovery, порядка завершения
  и запуска GUI вместе с worker прошли. Проверки запуска `RBLStudio.cmd` и
  `RBLStudio.vbs` с передачей Unicode-пути с пробелами и корректным завершением
  также пройдены. В VBS исправлен параметр отображения окна: ранее он скрывал
  саму IDE, теперь скрывается только хост сценария.
- Установленная Windows GUI прошла 30/30 проверок сохранения и побайтного
  восстановления документов; проверка шести тем и фокуса прошла 6/6, включая
  Ctrl+F/Esc; запуск worker — 1/1. В `SaveDocument` теперь используются
  UTF-8-байты Scintilla из владеющего буфера `GetTextRaw()`, а не результат
  `GetText().ToUTF8()` на временном объекте `wxString`; live-тест на Linux
  подтвердил корректное повторное сохранение после ENOSPC.
- Установленная GUI прошла `tests/wx_gui_output_truncation.py`: тестовый worker
  сначала отправил событие с чужим `request_id`, затем корректное событие
  потери вывода. UI automation подтвердила, что первое событие игнорируется,
  а для второго отображается ровно одно предупреждение с точными значениями
  7 кадров и 8 192 байта; статус `Output truncated` сохраняется после
  `Finished`. Следующая обычная задача завершилась со статусом `Finished` без
  дополнительного предупреждения. Этот тест проверяет GUI-приёмник событий;
  подсчёт потерь и восстановление реального worker независимо проверены
  нативным стресс-тестом backpressure/recovery.
- `tests/wx_gui_worker_startup.py` также прошёл через реальный `RBLStudio.cmd`
  с устаревшим путём `wx-ui-win-0.8.1`: правильная пара из `bin/` запустилась,
  worker был найден, а сохранённый путь исправлен и записан.
- Приёмка в pristine VM исключена как недоступная и не отмечается как PASS.
  RBL Studio 0.8.2 опубликован из tagged source tree с раскрытыми ограничениями;
  приёмка установки на чистой машине и юридическое согласование не заявляются.
  Наблюдение за файлами недоступно в сборке MSYS2 wxWidgets
  (`wx/fs_watcher.h` отсутствует, `wxUSE_FILESYSTEM_WATCHER=0`); используемый
  fallback — повторное сканирование при сворачивании и раскрытии.

Annotated tag `v0.8.2` указывает на релизный commit
`683e35e439845e130687493a8ac6565ed9a28489`. В GitHub Release нет вручную
прикреплённых assets: опубликованный source snapshot — это дерево репозитория
по указанному тегу.

## RBL 0.8.1 — опубликованный релиз (2026-11-17)

RBL Studio 0.8.1 опубликован 2026-11-17 как [`v0.8.1`](https://github.com/Reiwa-111/RBL/releases/tag/v0.8.1). Предыдущий
source snapshot `v0.8.0-r2` остался без изменений.

### Добавлено

- Нативный first-run setup/installer wizard в wxWidgets IDE. Он проверяет
application root, worker, Python runtime и compiler toolchain, сохраняет
per-user настройки, поддерживает явный development path из source checkout и
может асинхронно запускать платформенный user-scope Install / Repair при наличии
полного installer payload. Wizard также можно повторно открыть из Settings.
- Нативный Linux build wxWidgets GUI + Rust worker и shell install path,
проверенные на Ubuntu 24.04 с системным wxWidgets 3.2.4
(`RBL_USE_SYSTEM_WX=1`). Для этого варианта GTK 3 и display stack остаются
системными зависимостями.
- Подготовка Flatpak payload с Linux app-local CPython; Windows runtime-файлы и
временный Python bytecode исключаются из staging payload. Локальный Flatpak
bundle собран и установлен; sandbox CLI-команды `version`, `doctor`, `check` и
`run` прошли.
- Восемь небольших программ RBL 0.8.x в `examples/v081/` и десять уроков на
  русском и английском: форматирование f-строк, managed strings/containers,
  диагностика, Runtime ABI, setup wizard, native IDE и Linux/Flatpak. Исходные
  двадцать beginner-уроков серии 0.7.2 повторно проверены компилятором 0.8.1.

### Изменено

- Модель GitHub release — tagged repository source tree. Отдельные ZIP/portable
archives, binary release assets и corresponding-source archives не являются
release deliverables или publication gates. Third-party notices, тексты лицензий,
provenance URLs и hashes остаются в репозитории; эта политика не отменяет
обязательств при распространении bundled third-party binaries.
- Windows DPI acceptance дополнена подтверждением пользователя, что реальный
mixed-DPI сценарий проверен успешно. В журнале отдельно записаны проверки
перемещения между мониторами, восстановления floating pane, миграции сохранённого
layout и восстановления окон из координат за пределами экрана.

### Проверки и явно указанные ограничения

- `python rbl.py test`: PASS; 63/63 direct ASM cases и 63/63 compiler
diagnostics. Windows CTest: 15/15. Linux CTest: 14/14. DPI static tests: 12/12.
- Flatpak payload tests: 6/6. Проверка документации: 103 Markdown-файла,
538 относительных ссылок, битых ссылок нет, иерархия заголовков EN/RU совпадает.
- Пользователь подтвердил успешное завершение двухчасового (7 200 секунд) Windows resource soak. Отмечен PASS по подтверждению пользователя; raw CSV/verdict и финальные хэши GUI/worker в этой рабочей сессии независимо не перепроверялись. Проверка на pristine VM не зафиксирована.
- Flatpak GUI/display/portal path и Flathub publication не объявляются принятыми.
  Нативная Linux GUI/install проверка ограничена Ubuntu 24.04.
- Binutils 2.47-4 остаётся отмеченным для CVE-2026-90801; документированная
область остаточного риска ограничена поддерживаемым compiler-generated COFF
workflow и не означает исправления upstream finding. Windows
`ReplaceFileW` destination-leaf race остаётся задокументированной задачей для
0.9. POSIX existing-target save работает fail-closed, если atomic exchange
недоступен.
- Third-party notices и provenance присутствуют, но эти release notes не являются
юридическим заключением или общим разрешением на распространение bundled binaries.

Релиз 0.8.1 опубликован. Подготовка учебных материалов, очистка и regression завершены. Двухчасовой soak отмечен PASS по подтверждению пользователя; pristine-VM и интерактивный Flatpak GUI/portal остаются непроверенными. Annotated tag указывает на release commit; main также содержит это post-publication обновление документации.

## RBL 0.8.0 — полноценный релиз

RBL Studio 0.8.0 — полный релиз языка RBL, его нативного компилятора/runtime и
IDE на wxWidgets. Windows x86-64 payload поставляется как готовый к запуску
checkout: в корне проекта лежат GUI, Rust worker, app-local CPython и
assembler/linker runtime, необходимые для сборки и запуска программ на RBL.
Запускайте `RBLStudio.cmd` (GUI) или `rbl.cmd` (CLI) прямо из корня проекта;
отдельный архив для распространения не создаётся. Из тех же исходников
собирается Linux x86-64 payload.

**Статус публикации:** checkout 0.8.0 опубликован 2026-11-15 как **полный
релиз `v0.8.0-r2`**
(`https://github.com/Reiwa-111/RBL/releases/tag/v0.8.0-r2`). Бинарные assets не
прикреплены: распространяемый payload — это исходный checkout на этом теге.
Более ранняя запись GitHub `v0.8.0` от 2026-11-10 остаётся pre-release
placeholder без assets и всё ещё содержит повреждённый пример; её не двигали.
Открытые acceptance- и legal-условия перечислены в разделе
[Ограничения и условия публикации](#ограничения-и-условия-публикации).

## Состав поставки

Payload 0.8.0 — это корень репозитория (checkout). Это переносимая папка
приложения, а не база installer'а: внутри нет install manifest, uninstaller'а и
интеграции с registry/XDG. Отдельные ZIP/tar.zst архивы не создаются. Прежние
архивы (Windows 578 файлов / Linux 5 149 файлов) удалены 2026-11-15 при смене
модели поставки; их хэши сохранены в исторических audit- и verification-
материалах.

### Что входит в checkout

- `bin/win-x86_64/studio/rbl-studio-wx.exe` — нативная IDE на wxWidgets 3.2 +
  Scintilla вместе с runtime-DLL wxWidgets/MinGW.
- `bin/win-x86_64/studio/rbl-studio-worker.exe` — Rust backend компилятора и
  инструментов.
- App-local CPython 3.14.10 в `runtime/python`, урезанный до модулей, которые
  используют backend RBL и regression suite (~9 МБ; необязательные расширения
  TLS/SQLite/zstd/decimal/XML удалены).
- Компилятор, runtime и CLI RBL (`rbl`, `rbl.py`, `rbl.cmd`, `RBLStudio.cmd`,
  `RBLStudio.sh`, `RBLStudio.vbs`).
- Замыкание assembler/linker для сборки пользовательских программ: GNU `as`/`ld`
  из закреплённого MinGW-w64 UCRT64 bundle в Windows; встроенный Clang assembler
  и LLD в Linux.
- Сторонние notices в `THIRD_PARTY_NOTICES.txt` и лицензии компонентов в
  `licenses/`, `runtime/python/licenses/` и `toolchain/*/`.

### Быстрый старт в Windows

1. Откройте checkout репозитория; распаковывать архив не нужно.
2. Запустите `RBLStudio.cmd` из корня проекта (или
   `bin\win-x86_64\studio\rbl-studio-wx.exe` напрямую).
3. Launcher задаёт application root; GUI находит worker рядом со своим
   executable и app-local Python в `runtime/python`. Переменные `RBL_*`,
   системный Python, MSYS2 и компилятор не нужны.

### Быстрый старт в Linux

Готовый Linux-архив удалён 2026-11-15 при смене модели поставки. Соберите
нативный payload из тех же исходников через `tools/build_wx_ide.sh`, затем
запустите:

```bash
./RBLStudio.sh          # GUI
./rbl version           # CLI
```

Нативная Linux-сборка выполнена и проверена на Ubuntu 24.04. Текущий ELF floor —
GLIBC 2.39 / GLIBCXX 3.4.32 (см. `LINUX_ABI_AUDIT.txt`); для более старых
дистрибутивов нужна пересборка под старый sysroot. Нативный shell-пакет
использует host GTK 3/display stack. Flatpak-путь поставляет GTK через
`org.gnome.Platform` 51.

## Added

- Ограниченные спецификаторы форматирования f-строк: символ заполнения,
  выравнивание, минимальная ширина, точность чисел с плавающей точкой и явные
  типы преобразования целых, вещественных значений и строк. Грамматика и
  границы определены в [справочнике синтаксиса](reference/syntax.md).
- Диагностика с именем файла, строкой, столбцом, меткой этапа компилятора,
  фрагментом исходного кода и кареткой для лексического и синтаксического
  анализа, семантической проверки и генерации кода.
- Управляемое Runtime время жизни динамических строк, интегрированное с
  консервативным неподвижным mark-and-sweep collector для строк и контейнеров.
  Ограничения заимствования строк из нативного C и границы collector
  документированы явно.
- Дескриптор Runtime ABI и проверка совместимости. Версия ABI независима от
  версии языка/компилятора; текущая версия Runtime ABI — `1.2.0`.
- Готовый пакет IDE на wxWidgets с app-local Python backend и встроенным
  assembler/linker замыканием: установленные действия check/build/run/format
  работают без developer checkout и системного Python.

## Changed

- Компилятор разделён на специализированные C translation units с приватными
  интерфейсами модулей. Поиск переменных, функций и строковых констант
  использует hash-индексы, сохраняя детерминированный порядок исходных данных и
  поведение разрешения имён функций.
- Динамические строки стали объектами, которыми владеет Runtime. Программы на
  RBL не должны вручную освобождать payload управляемых строк; см.
  [модель выполнения](explanation/execution-model.md).
- Добавлены safe points для сборки мусора. Для быстрых целочисленных циклов
  вызовы safe point пропускаются внутри итераций только тогда, когда компилятор
  доказывает отсутствие аллокаций и изменения указательных корней.
- Система сборки отслеживает compiler modules, приватные заголовки, ABI-исходники
  и зависимость от версии; отдельные object-файлы поддерживают инкрементальную
  и параллельную сборку.
- C entry points общего container Runtime централизованы в `runtime/rbl_abi.h`;
  Linux/Windows bootstrap paths теперь строго проверяют отсутствующие и
  повторные прототипы.
- Для сравнения пяти реализаций добавлена корректно названная команда/Makefile
  target `bench5way`; `bench3way` сохранена как alias обратной совместимости.
- Основной launcher/install target RBL Studio переведён на C++20/wxWidgets 3.2 +
  Scintilla с отдельным процессом Rust `rbl-studio-worker`. IDE открывает
  текстовые документы разных расширений, сохраняя поддержку компиляции только
  для `.rbl`.
- Уточнены бюджеты памяти редактора, резервирование истории страниц и проверки
  границ Replace All; обход дерева проекта получил общий лимит сканирования.
- Одноразовое состояние разделено на `build/cache/` (собранные пользовательские
  программы и скачанные upstream sources) и `build/output/` (IDE, Cargo,
  bootstrap и упаковка). `rbl.py clean`/`make clean-cache` трогают только кэш;
  `make clean-build`/`make clean` — только выходы.

## Fixed

- Улучшено отслеживание позиций в UTF-8, для LF/CRLF/CR и фрагментов
  интерполяции f-строк: ошибки указывают на исходный файл, а не временный
  фрагмент.
- Ошибки выделения памяти collector стали транзакционными: неудачная сборка
  мусора сохраняет существующую кучу и допускает повторную попытку.
  Структуры аллокации проверяются детерминированными OOM-тестами.
- Согласовано форматирование f-строк в Linux и Windows, включая ширину Unicode
  code points и граничные случаи fill/alignment.
- Исправлены зависимости сборки: Linux rebuild script и обе платформенные
  toolchain-ветки включают ABI- и formatting-runtime objects.
- Исправлено SysV AMD64 stack alignment в местах вызова libc/helpers из Linux
  Runtime, включая error exits и общие arithmetic overflow paths; добавлены
  инструментальный regression harness и статическая проверка control-flow.
- Артефакты сборки изолированы по identity исходника и target backend: одинаковые
  имена файлов и одновременные WSL/native-сборки больше не используют общие
  outputs.
- Исправлен POSIX save-rollback gap, когда символическая ссылка могла подменить
  destination в последнем окне exchange. Вытесненная запись теперь
  идентифицируется без следования по ссылке; rollback выполняется только пока
  обе записи сохраняют проверенные identities. Windows orphan-temp cleanup теперь
  удаляет по открытому handle.

## Запись о проверке

Все результаты ниже перепроверены 2026-11-15 на текущем checkout.

- Проходят 63/63 direct-assembly regression теста RBL (`tests/run_tests.py`).
- Диагностический suite из 63 сценариев: 45 ошибок исходника, 8 корректных
  контрольных программ, 4 ожидаемые runtime errors и 6 тестов некорректных UTF-8
  последовательностей.
- Windows wx CTest: **12/12 passed**. Linux wx CTest: **11/11 passed**.
- Корень checkout собран из portable installer staging tree; install state,
  build-кэши и CMake build directories отсутствуют.
- Нативный запуск Windows из корня checkout с PATH только из System32 и без
  переменных `RBL_*`: `rbl.cmd version` → `RBL 0.8.0`, `rbl.cmd check` и
  `rbl.cmd run` проходят; `rbl-studio-wx.exe` открывает окно `RBL Studio` и
  запускает worker.
- Прежний нативный запуск Linux из удалённого `tar.zst` на ext4 под WSLg
  (историческое свидетельство): окно GUI живо, дочерний worker-процесс
  присутствует.
- Linux installed CLI/worker acceptance проходит в минимальном PATH только из
  coreutils и `bash`/`dirname` — без системных `python3`, `cc`, `gcc` и `make`.
  App-local CPython 3.14.10 выполняет `initialize`, `check`, `run`, worker и
  `clean`.
- Corresponding source в checkout: дерево Rust worker (`rbl-ide/worker`),
  исходники wxWidgets IDE (`rbl-ide/wx-ui`) и закреплённый Windows toolchain
  bundle с `SOURCE_CODE.md` и манифестом. Крупные upstream-архивы corresponding
  source (MSYS2 toolchain, CPython, python-build-standalone, wxWidgets) в
  checkout не входят; их точные source-локации и хэши записаны в
  `toolchain/windows-x86_64/SOURCE_CODE.md`. Публичный маршрут поставки source
  всё ещё требует одобрения владельца/юриста.

## Ограничения и условия публикации

Это измеренные ограничения payload, а не формулировки pre-release:

1. **Интерактивная приёмка IDE не завершена.** Полный ручной GUI checklist, live
   DPI 125–200% на нескольких мониторах, приёмка всех тем и 7 200-секундный
   resource soak не выполнены. Startup smoke и статические GUI-тесты проходят.
2. **Приёмка в pristine environment не завершена.** Пакеты проверены на build
   host и в изолированных каталогах, но не на свежей VM без developer caches.
3. **Юридическое согласование source delivery ожидается.** Архивы corresponding
   source включены и проверены по хэшам, но текст публичного раскрытия и
   written offer для release page не получили одобрения владельца/юриста.
4. **Базовая линия Linux.** Нативный Linux binary требует GLIBC 2.39 / GLIBCXX
   3.4.32 и host GTK 3. Это не универсальный Linux binary.
5. **Windows save race.** У `ReplaceFileW` нет destination-identity
   compare-and-swap; оставшаяся path-based leaf race документирована для 0.9.
   Поддерживаемый workflow принимает остаточный риск CVE-2026-90801 только для
   compiler-generated COFF objects, без произвольного object input и без
   `--gc-sections`.
6. **История тега.** Публичный тег `v0.8.0` всё ещё содержит повреждённый
   `examples/utilities/source-WUDMB5.rbl`. Рабочее дерево и оба релизных архива
   содержат исправленный файл размером 1 093 байта. Финальный релиз должен быть
   выпущен из нового commit/tag; существующий тег нельзя двигать задним числом.

Во время подготовки этих заметок публикация, upload, перемещение тега и смена
release-статуса не выполнялись.

## Правила ведения заметок

- Записывайте только реализованное пользовательское поведение в категориях
  **Added**, **Changed** или **Fixed**.
- Не описывайте идеи и задачи roadmap как доступные функции.
- Добавляйте дату публикации и финальные ссылки на assets только после
  фактической публикации релиза.
