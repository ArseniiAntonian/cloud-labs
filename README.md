# Облачные технологии

[Результаты запуска](https://github.com/ArseniiAntonian/cloud-labs/actions/runs/51010544118) · [Контейнер в GHCR](https://github.com/ArseniiAntonian/cloud-labs/pkgs/container/cloud-labs) · [Видеоотчёт на английском](https://raw.githubusercontent.com/ArseniiAntonian/cloud-labs/main/05-design/CourseSeat.mp4)

| Работа | Что проверяется | Материалы и запуск |
| --- | --- | --- |
| Docker Compose | API пишет задачу в PostgreSQL. После удаления и повторного создания двух контейнеров совпадают ID и текст. | [Dockerfile, Compose и команды](03-docker/) |
| Kubernetes | Клиент на хосте обращается к Nginx через NodePort и получает ответы от трёх реплик. | [Манифесты, запуск и проверка](04-kubernetes/) |
| Микросервисы | Бронирование последнего места, конкурентные запросы и повторная доставка событий. | [Диаграммы, расчёты и видео](05-design/) |
| RabbitMQ | Три ключа маршрутизации, ручное подтверждение и проверка причины отказа в DLQ. | [Producer, consumer и команды](06-rabbitmq/) |
| CI/CD | Статический анализ, модульные и интеграционные тесты, публикация образа backend. | [Пайплайн](07-ci/) и [конфигурация GitLab CI](.gitlab-ci.yml) |

## Результаты контрольного запуска

- [Compose](https://github.com/ArseniiAntonian/cloud-labs/actions/runs/51010544118/job/157485427150) вернул прежнюю запись с ID 2 после пересоздания контейнеров. В DLQ найдено сообщение с делителем 0, очередью-источником `calc.divide` и причиной `rejected`.
- [Kubernetes](https://github.com/ArseniiAntonian/cloud-labs/actions/runs/51010544118/job/157485427019) вернул ответы от трёх действующих Pod одного ReplicaSet с суффиксами `9t4pz`, `b7nwz` и `bmgln`.
- [Проверка Python](https://github.com/ArseniiAntonian/cloud-labs/actions/runs/51010544118/job/157485426542) прошла Ruff и четыре теста. Опубликованный образ можно получить по неизменяемому идентификатору из [инструкции CI/CD](07-ci/).

## Как воспроизвести

Для всех трёх стендов нужны Docker с Compose v2 и Buildx, Python 3, curl, kind и kubectl. Команды запускают локальные стенды и оставляют их доступными для проверки. Условия и команды остановки приведены в каждом разделе.

```sh
git clone https://github.com/ArseniiAntonian/cloud-labs.git
cd cloud-labs
sh 03-docker/test.sh
sh 04-kubernetes/deploy.sh
sh 06-rabbitmq/test.sh
```

В CI приложения работают на временных машинах GitHub Actions. После завершения заданий машины удаляются. Результаты можно проверить в журнале запуска, повторив команды на своей машине или через Run workflow в Actions.
