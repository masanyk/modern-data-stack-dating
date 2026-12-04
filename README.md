# Modern Data Stack — дейтинг-сервіс (Варіант 16)

Навчальний ELT-конвеєр з дисципліни «Технології сховищ даних».
Предметна область: дейтинг-сервіс. Таблиці: `profiles`, `locations`, `subscription_tiers` (довідники), `matches`, `messages_sent` (факти) + `app_reviews` (додаткове завдання).

## ЛР1. Data Lake Ingestion (Extract & Load)

**Архітектура:** Python (Faker + Pandas) → Parquet (`data_lake/`) → PostgreSQL 15 у Docker (схема `raw`).

Дані навмисно «брудні»: ~10% `email = NULL`, ~5% дублікатів профілів, ~20% порожніх коментарів у відгуках.

### Запуск
```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
docker compose up -d           # PostgreSQL на localhost:5432
python load_to_dwh.py          # генерує дані і завантажує їх у raw
```

| Таблиця raw | Рядків |
|---|---|
| locations | 12 |
| subscription_tiers | 4 |
| profiles | 1050 (1000 унікальних + 50 дублікатів) |
| matches | 4000 |
| messages_sent | 15000 |
| app_reviews | 1500 |

## ЛР2. Analytics Engineering з dbt

dbt-проєкт `dating_dbt/` трансформує шар `raw` у схеми `staging` (views) і `marts` (tables) за схемою «зірка» (Кімбалл).

- **staging:** `stg_profiles` (дедуплікація `ROW_NUMBER()`, `COALESCE` для email), `stg_locations`, `stg_subscription_tiers`, `stg_matches`, `stg_messages_sent`, `stg_app_reviews`
- **marts:** `dim_profiles`, `dim_locations`, `dim_subscription_tiers`, `fct_matches` (з `messages_count` і `total_subscription_value`), `fct_messages_sent`

```bash
cd dating_dbt
$env:DBT_PROFILES_DIR="."      # PowerShell
dbt debug
dbt run
```

## ЛР3. Оркестрація в Apache Airflow + Data Quality Gates

Airflow 2.10 запускається в Docker (`airflow standalone`, образ із вбудованим dbt), бо на Windows він нативно не працює.
DAG `dating_elt_pipeline` (`airflow/dags/dating_pipeline.py`), розклад `@daily`:

```
extract_and_load_raw_data (PythonOperator) >> dbt_run_transformations (BashOperator) >> dbt_test_data_quality (BashOperator)
```

`dating_dbt/models/staging/schema.yml` містить 12 тестів: `unique` / `not_null` для `stg_profiles.profile_id`, `accepted_values`, `relationships` тощо. Усі 12 проходять (PASS=12).

```bash
docker compose up -d --build   # http://localhost:8080, логін admin / admin
```

![Airflow Graph](images/lab3_airflow_graph.jpg)

## ЛР4. BI (Metabase) та Data Lineage (dbt docs)

Metabase працює в тому ж `docker-compose.yml` і підключається до DWH за хостом `dwh_postgres` (ім'я сервісу у Docker-мережі, а не `localhost`).
На цій машині порт 3000 зайнятий, тому Metabase опубліковано на **http://localhost:3001**.

Дашборд «Дейтинг-сервіс: аналітика»:
- **Кількість метчів по днях** — лінійний графік по `fct_matches`;
- **Топ-5 користувачів за кількістю метчів** — `fct_matches` JOIN `dim_profiles`, стовпчикова діаграма (додаткове завдання);
- **Профілі за рівнем підписки** — кільцева діаграма по `dim_profiles`.

![Metabase](images/lab4_metabase_dashboard.jpg)

Документація моделей описана в `models/marts/schema.yml` (Docs as Code):
```bash
cd dating_dbt
dbt docs generate
dbt docs serve --port 8081     # 8080 зайнятий Airflow
```

Lineage для `fct_matches`:
![Lineage fct_matches](images/lab4_lineage_fct_matches.jpg)

Повний граф: sources → staging → marts (додаткове завдання):
![Lineage full](images/lab4_lineage_full.jpg)

## Підсумкова архітектура

```
Python (Faker, Pandas) ──► Parquet (data_lake/) ──► PostgreSQL raw ──► dbt staging ──► dbt marts ──► Metabase
                     └──────────────── оркестрація: Apache Airflow (Docker) ────────────────┘
```

| Компонент | Технологія | Адреса |
|---|---|---|
| Сховище (DWH) | PostgreSQL 15 (Docker) | localhost:5432 |
| Трансформації | dbt-postgres 1.10 | — |
| Оркестрація | Apache Airflow 2.10 (Docker) | localhost:8080 |
| BI | Metabase (Docker) | localhost:3001 |
| Документація | dbt docs | localhost:8081 |

---
Виконав: Процак М.С., група КІ-402, варіант 16.
