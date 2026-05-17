# HW8 - Мониторинг ML-системы

## SLO (Service Level Objectives)

| Метрика              | SLO     | Алерт                     |
| -------------------- | ------- | ------------------------- |
| Latency p95          | < 1 сек | HighLatency (2 мин)       |
| Error Rate           | < 1%    | HighErrorRate (1 мин)     |
| Model Accuracy (mAP) | > 0.7   | ModelAccuracyDrop (5 мин) |
| Data Drift (PSI)     | < 0.2   | DataDriftDetected (5 мин) |
| Availability         | > 99%   | -                         |

---

## Шаг 1. Дерево метрик

Сгенерировано в `metrics_tree.py`. Выходной файл: `metrics_tree.png`.

```bash
uv run python metrics_tree.py
```

**Бизнес:** Выручка, CTR бренда, Доступность  
**Приложение:** Latency p95, Error Rate, Throughput  
**ML:** mAP, Data Drift (PSI), Model Degradation  
**Инфраструктура:** CPU/GPU%, RAM/VRAM%, Queue Depth

---

## Шаг 2. Запуск окружения

```bash
# 0. Установить зависимости
uv sync

# 1. Запустить ML-сервис
uv run python ml_service.py   # порт 8000

# 2. Запустить Prometheus + Grafana
docker-compose up -d

# 3. Prometheus UI:  http://localhost:9090
# 4. Grafana:        http://localhost:3000  (admin/admin)
```

### Grafana - подключить datasource

1. Configuration → Data Sources → Add → Prometheus
2. URL: `http://prometheus:9090`
3. Save & Test

### Grafana - дашборд

Dashboard уже provisioned автоматически из `grafana/provisioning/dashboards/ml_dashboard.json`.

### Grafana - запрос p95 latency

```promql
histogram_quantile(0.95, sum(rate(request_latency_seconds_bucket[5m])) by (le))
```

### Проверка алерта (искусственная нагрузка)

```bash
# Вызвать slow endpoint - latency > 2.5s
for i in $(seq 1 20); do curl -s http://localhost:8000/slow & done; wait
```

Алерт `HighLatency` перейдёт в `Firing` через 2 минуты.

---

## Шаг 3. Дрифт данных и деградация модели

```bash
uv run python drift_demo.py
```

**Результат:**

- Дрифт обнаружен: **True** (83% признаков дрейфуют)
- Accuracy на эталоне: **1.000**
- Accuracy на дрейфующих данных: **0.289**
- **Деградация: 71.1%**

Отчёты: `data_drift_report.html`, `model_degradation_report.html`

---

## Шаг 4. DQOps

```bash
uv add dqops
DQO_HOME=./dqops-userhome uv run python -m dqops
# Перейти в браузер: http://localhost:8080
# 1. Подключить БД (MySQL/PostgreSQL)
# 2. Импортировать таблицу
# 3. Изменить тип столбца в БД - появится инцидент во вкладке Incidents
```

SQL для создания инцидента:

```sql
CREATE TABLE users (id INT, name VARCHAR(100), age INT);
INSERT INTO users VALUES (1, 'Alice', 25), (2, 'Bob', 30);

-- Изменяем структуру - DQOps обнаружит схему-дрифт:
ALTER TABLE users DROP COLUMN age;
```

---

## Шаг 5. Архитектура Virtual Product Placement

Схема сгенерирована в `vpp_architecture.py`. Выходной файл: `vpp_architecture.png`.

```bash
uv run python vpp_architecture.py
```

**Выбрана архитектура Kappa** (только потоковая обработка):

- **Почему не Lambda?** Данные - видеопоток в реальном времени. Батч-слой избыточен: нет смысла переобрабатывать видео постфактум, если бренд вставляется сразу при стриминге. Kappa проще в поддержке - один код, один путь обработки.
- **Kafka** как шина: `raw-frames → detected-frames → branded-frames`
- **YOLO** детектирует объекты (здания, одежду, поверхности)
- **Inpainting/Brand Insertion** - генеративный ИИ вставляет логотип
- **Geo & Profile Selector** выбирает бренд по стране/профилю зрителя
- **Prometheus + Grafana + MLflow** - мониторинг latency, дрифта, mAP

---

## Структура репозитория

```
hw8/
├── .gitignore
├── pyproject.toml
├── uv.lock
├── docker-compose.yml
├── prometheus.yml
├── alert_rules.yml
├── ml_service.py
├── drift_demo.py
├── metrics_tree.py
├── vpp_architecture.py
├── grafana/
│   └── provisioning/
│       ├── datasources/prometheus.yml
│       └── dashboards/
│           ├── dashboard.yml
│           └── ml_dashboard.json
├── screenshots/
│   ├── alerts.png
│   └── dashboard.png
├── data_drift_report.html
├── model_degradation_report.html
├── metrics_tree.png
├── vpp_architecture.png
└── dqops-userhome/
```
