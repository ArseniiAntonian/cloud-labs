# Kubernetes · внешний frontend и три backend

Путь запроса с машины вне кластера

```text
127.0.0.1:18084 → kind node:30084 → frontend Service → nginx:8080
                                → backend Service:80 → один из трёх Pod:8080
```

Docker перенаправляет порт хоста на NodePort узла kind. Клиенту на хосте доступен frontend без kubectl port-forward. Backend имеет только ClusterIP. Nginx передаёт исходные путь и query string. Имя Pod в ответе показывает, какая реплика ответила.

## Запуск с нуля

Нужны Docker с Buildx, kind, kubectl, Python 3 и свободный порт 18084. Скрипт создаёт локальный кластер `campus-lab`, переключая текущий контекст kubectl при создании, и использует namespace `campus`. Для повторного запуска используйте тот же скрипт.

```sh
cd 04-kubernetes
sh deploy.sh
kubectl --context kind-campus-lab -n campus get deploy,pods,svc -o wide
curl -fsS 'http://127.0.0.1:18084/courses/cloud?week=4'
python3 test.py
```

Ожидается ответ вида `{"pod":"backend-…","path":"/courses/cloud?week=4"}`. Тест выполняет до 60 запросов и проверяет, что путь сохранён и ответили три разных Pod. В Linux с маршрутом до сети узла можно также обратиться по его IP.

```sh
node_ip=$(kubectl --context kind-campus-lab get node campus-lab-control-plane -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}')
curl -fsS "http://$node_ip:30084/"
```

После демонстрации удалить именно этот учебный кластер можно командой `kind delete cluster --name campus-lab`.

Манифесты — [backend Deployment](manifests/backend-deployment.yaml), [backend Service](manifests/backend-service.yaml), [frontend Deployment и ConfigMap](manifests/frontend-deployment.yaml), [frontend Service](manifests/frontend-service.yaml).
