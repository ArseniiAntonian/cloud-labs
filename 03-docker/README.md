# Две службы в Docker Compose

Клиент обращается по HTTP к Flask на порту 18083. Приложение выполняет параметризованные SQL-запросы к `db:5432` в сети Compose. У PostgreSQL нет опубликованного порта. Инициализация пустой БД выполняется один раз, файлы хранятся в именованном томе `tasks`.

Нужны Docker с Compose v2 (с поддержкой `--wait`), curl, Python 3 и свободный порт 18083. Команды выполняются из корня репозитория.

```sh
cd 03-docker
docker compose up -d --build --wait
docker compose ps
curl -fsS http://127.0.0.1:18083/tasks
curl -i -H 'Content-Type: application/json' -d '{"title":"Prepare demo"}' http://127.0.0.1:18083/tasks
docker compose restart
docker compose up -d --wait
curl -fsS http://127.0.0.1:18083/tasks
```

При первом чтении видна запись `Read the course notes`. POST возвращает 201 и объект с полями `id` и `title`. После перезапуска запрос возвращает тот же объект в списке последних 100 заданий.

## Автоматическая проверка

```sh
sh test.sh
docker compose down
```

Тест отклоняет пустое название с 400, создаёт запись с уникальным маркером и пересоздаёт оба контейнера. Он сравнивает ID и текст до и после. Флаг `-v` при удалении проекта удалит и данные. Для локального стенда используется демонстрационный пароль. Свой можно указать через `DB_PASSWORD` до первой инициализации тома.

Оба образа собираются локально из [Dockerfile API](api/Dockerfile) и [Dockerfile БД](db/Dockerfile). Базовые образы в Docker Hub — [Python](https://hub.docker.com/_/python) и [PostgreSQL](https://hub.docker.com/_/postgres).
