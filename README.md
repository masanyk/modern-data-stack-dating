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
