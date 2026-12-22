# RabbitMQ · маршрутизация вычислений

Нужен Docker с Compose v2. Из корня репозитория выполните

```sh
cd 06-rabbitmq
docker compose up -d --build --wait
docker compose logs -f producer consumer
```

Каждые две секунды producer публикует JSON с ID и двумя числами в direct exchange `calc`. Ключ маршрутизации выбирает очередь. Consumer подписан на все три очереди, пишет результат в stdout и подтверждает обработку вручную.

| Ключ | Очередь | Пример | Ожидается |
| --- | --- | --- | --- |
| add | calc.add | 12 + 3 | 15 |
| multiply | calc.multiply | 7 × 6 | 42 |
| divide | calc.divide | 18 ÷ 3 | 6.0 |
| divide | calc.divide | 9 ÷ 0 | reject → errors / failed → calc.dlq |

При некорректном JSON, ошибке вычисления или неверных типах consumer вызывает `basic_reject(requeue=False)`. RabbitMQ переносит сообщение через dead-letter exchange в `calc.dlq`. Производитель использует publisher confirms, сообщения persistent, очереди durable. Доставка допускает повторную обработку после сбоя.

## Проверка и остановка

После выхода из просмотра логов по Ctrl+C выполните

```sh
sh test.sh
docker compose exec broker rabbitmqctl list_bindings source_name destination_name routing_key
docker compose exec broker rabbitmqctl list_queues name messages_ready
docker compose down
```

Тест проверяет три результата, читает одно сообщение DLQ и сверяет делитель, источник и причину в заголовке `x-death`. Затем возвращает сообщение в очередь. Ошибочный пример повторяется каждые восемь секунд, поэтому для завершения демонстрации остановите стенд. Том `messages` сохраняет очередь между запусками. Порты брокера доступны только внутри сети Compose. Для своего пароля задайте `BROKER_PASSWORD` перед созданием тома.
