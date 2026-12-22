# CI/CD для backend

[Запуск GitHub Actions № 51010544118](https://github.com/ArseniiAntonian/cloud-labs/actions/runs/51010544118) · [GitHub Container Registry](https://github.com/ArseniiAntonian/cloud-labs/pkgs/container/cloud-labs) · [Собранный коммит](https://github.com/ArseniiAntonian/cloud-labs/commit/c4f7393e7aaeb885facd62d6003c3f9bdeeed23a)

Манифест контрольного образа в GHCR имеет digest `sha256:79049bb0cfc684f566a6b9bdf8064b5ec083e82b56af7806345ccec27c4bf5ca`. Получить образ по содержимому можно командой

```sh
docker pull ghcr.io/arseniiantonian/cloud-labs@sha256:79049bb0cfc684f566a6b9bdf8064b5ec083e82b56af7806345ccec27c4bf5ca
```

## Выполнение

1. В [конфигурации GitLab](../.gitlab-ci.yml) определены две стадии. В verify Ruff проверяет исходники и unittest проверяет HTTP-ответы, операции, подтверждения и отказы. В publish Docker Buildx собирает backend и публикует его с полным SHA коммита.
2. [GitHub Actions](../.github/workflows/labs.yml) предоставляет среду и запускает команды из секций script обоих заданий через [run_job.py](run_job.py). В отдельных заданиях выполняются интеграционные проверки Compose и Kubernetes. Публикация начинается после успеха всех трёх проверок.
3. Runner получает временный GITHUB_TOKEN с правом packages: write только для задания publish. После отправки образа проверяется его манифест и сохраняется архив campus-backend. Изменения только в отчёте или Markdown не требуют пересборки. Повторный запуск доступен через Actions → Cloud labs → Run workflow.

## Скачать и проверить без кластера

Сборка для Linux x86-64. На ARM для этой команды понадобится эмуляция amd64 в Docker.

```sh
image=ghcr.io/arseniiantonian/cloud-labs:c4f7393e7aaeb885facd62d6003c3f9bdeeed23a
docker pull --platform linux/amd64 "$image"
docker run -d --rm --platform linux/amd64 -p 127.0.0.1:18087:8080 --name campus-check "$image"
curl --retry 5 --retry-connrefused -fsS 'http://127.0.0.1:18087/courses/cloud?week=4'
docker stop campus-check
```

В JSON ожидаются имя контейнера в поле pod и строка /courses/cloud?week=4 в поле path.

## Воспроизвести CI локально

Из корня репозитория в виртуальном окружении Python 3.12 выполните

```sh
python -m pip install PyYAML
python 07-ci/run_job.py verify
```

## Запуск в GitLab

Для GitLab нужен проект с включённым Container Registry и Docker Runner с поддержкой Docker-in-Docker по TLS. Runner должен предоставлять сервису dind привилегированный режим и общий том /certs/client с контейнером задания. При push в ветку по умолчанию GitLab подставляет стандартные переменные CI_REGISTRY, CI_REGISTRY_IMAGE, CI_REGISTRY_USER, CI_REGISTRY_PASSWORD, CI_PROJECT_URL и CI_COMMIT_SHA. Образ уйдёт в реестр этого проекта. Ссылка выше ведёт на фактически выполненный запуск в GitHub Actions.
