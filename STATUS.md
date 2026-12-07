# Охта Клуб — актуальная карточка
project_id: okhta-landing-001
Обновлено: 06.12.2026, UTC. Координатор: Густав. Задачи: GUSTAV-MEMORY-001; доставка уточнена GUSTAV-DELIVERY-001 (Telegram1091).

## Цель и состояние
Одностраничный лендинг клуба единоборств: направления, тренеры, расписание, цены, тестовая форма заявки. Стадия: опубликованный тестовый предпросмотр, не завершённый production/Bootstrap.
Адрес: https://185.233.3.91/ohta_club/
Служба: ohta-preview.service.
Последняя проверка публикации 06.12, 18:40:57 UTC: HTTPS200; gustav_publish — published, exit0; итог active=true, version_matches=true, recovery_required=false. Бесплатное пробное групповое занятие у Александра подтверждено для детей и взрослых в четырёх блоках. Отказ чужой сессии проверен.
Telegram-управление start/stop/status подтверждено: полный цикл stop/404/start/200 PASS (Telegram947), а не только наличие инструкции.

## Рабочее место
Репозиторий: /home/openclaw/projects/okhta-landing-001/repo
Сессия: agent:main:okhta-landing-001-integration
Стек утверждён Telegram760: HTML/CSS/vanilla JS + JSON, Flask + SQLite.

## Незавершённое и следующий шаг
Форма тестовая: только вымышленные данные, локальное сохранение, без отправки тренерам; получатель не согласован. Фотографии и неподтверждённые условия тайского бокса остаются открытыми.
Git checkpoint/push не подтверждены: последний отчёт Telegram972 — отказ эскалации после DNS-сбоя, разрешённый Git-механизм не установлен; целевой remote git@github.com:ensofter/ohta_club.git. Bootstrap DEVELOPMENT_READY не подтверждён. Визуальная desktop/mobile-проверка последней правки не подтверждена.
Активный запуск не установлен. Следующее действие: передать владельцу эту карточку и остановиться; остальные этапы не начинать.

## Готовность, проверка, доставка
Правка1005: готова, публикация1075 проверена; повторно публиковать не нужно. Итог1075 передан координатору; отправка в Telegram подтверждена: ok=true, message_id=1078, 06.12.2026 18:42:00.458 UTC. Прочтение владельцем не подтверждено. Источник: docs/tasks/OKHTA-PUBLISH-1075.md, раздел GUSTAV-DELIVERY-001 (sessions_history: sessionId=c1254ca4-cf35-44ff-99a3-0a03ed158eff, messageId=9b72260f-b2da-4eb1-81f7-da384d2da661). Прежние UNKNOWN/PENDING уточнены найденной квитанцией; история сохранена в документе задачи. Повторный отчёт не отправлялся. Других актуальных готовых недоставленных результатов не установлено.

## Решения и ограничения
Project Runner: ROLLED_BACK_VERIFIED по подтверждению владельца Telegram887; переустановка без отдельного решения запрещена. Разработка независима от Runner. Telegram994 разрешает обычную публикацию порученных правок и краткий stop/start. Не менять службы, права, Gateway, модели и настройки сессий; не устанавливать инструменты.

## Основания
docs/tasks/OKHTA-PUBLISH-1075.md и -receipts.json; архив прежнего STATUS: docs/tasks/STATUS-history-before-GUSTAV-MEMORY-001.md (история, не актуальная карточка).
Workspace: tasks/GUSTAV-PUBLISH-001/STATUS.md; tasks/OKHTA-PROTOTYPE-001/TELEGRAM-CONTROL.md. Поручение: Telegram1081.


## GUSTAV-GIT-001 — Telegram1099, 06.12.2026
Git: BLOCKED_ADMIN. HEAD остаётся 031a7c2ae0de721d2a2d94d24937bd713860bd59; нового commit/SHA нет. Staging проверен пустым; STATUS.md изменён, docs/tasks/OKHTA-PUBLISH-1075.md untracked, есть другие изменения вне поручения.
Buffer использует фиксированный offline request/result Git-runner только своего репозитория. Комплект Охты создан bootstrap, но не установлен; исходный алгоритм требует всех dirty-файлов и не поддерживает требуемый выбор двух документов.
Подготовлена отдельная узкая поправка только копии комплекта Охты: snapshot HEAD с заменой STATUS.md и docs/tasks/OKHTA-PUBLISH-1075.md; посторонние изменения не включаются. Buffer и исходный комплект не изменены. Проверка на временном Git-репозитории с настоящим Gitleaks: PASS (точные два файла, сохранность прочих изменений, отказ staged, replay, отсутствие пустого коммита, отказ вне scope). Установка и live-проверка не выполнялись.
Предложение, patch, комплект и одна команда установки: /home/openclaw/.openclaw/workspace/tasks/GUSTAV-GIT-001/STATUS.md и proposed-autocommit/. Нужен отдельный административный допуск: служебный UID, Git-only path/oneshot, владение .git. Следующий шаг — решение владельца; самостоятельно установку не выполнять.
Карточка остаётся незакоммиченной. Push, remote, ключи, сайт, службы, Gateway, права и откатанный Project Runner не изменялись. Готовность: предложение проверено; подключение заблокировано. Доставка итога учитывается в workspace tasks/GUSTAV-GIT-001/STATUS.md отдельно.


## GUSTAV-GIT-001 — Telegram1116, 07.12.2026
Установленный request.py существует и прочитан. BLOCKED_PRECHECK: Git status/rev-parse отказали `detected dubious ownership`; command-scoped safe.directory не помог, постоянная Git-конфигурация не менялась. Обязательная проверка staging/diff не выполнена, поэтому заявка не подавалась, request ID/hash и новая квитанция отсутствуют. Текущий SHA и остаток dirty не подтверждены. Evidence: docs/tasks/GUSTAV-GIT-001-Telegram1116.md. Локально; push не выполнялся. Изменены только эта карточка и evidence; дальнейшая работа остановлена.


## GUSTAV-GIT-001 — Telegram1119, 07.12.2026
Штатное чтение с явными git-dir/work-tree и окружением Runner PASS; Git2.25.1, UID1000; staging пуст. Заявка только STATUS.md и docs/tasks/OKHTA-PUBLISH-1075.md подана установленным request.py: 8efb333d-31cc-4adb-a024-f4a57ce9738c, SHA256 e08b1bf22263d9f4b1bc8c5f043cf0ef4c3586993df68104910f88c41ba2dfb3. Квитанция FAIL/internal-error-see-operator, ID/hash сверены. HEAD остался 031a7c2ae0de721d2a2d94d24937bd713860bd59; нового commit нет. Полная квитанция и команды сохранены в docs/tasks/GUSTAV-GIT-001-Telegram1116.md. Требуется диагностика установленного Git-механизма оператором; повтор не выполнялся. Локально; push не выполнялся. Карточка обновлена после результата, дальнейшая работа остановлена.
