"""
Extract & Load: генеруємо дані та завантажуємо їх "як є" у шар raw
сховища PostgreSQL (Docker). Трансформацій тут немає — це робота dbt (ЛР2).
"""
import os

from sqlalchemy import create_engine, text

from data_generator import generate_all, save_to_data_lake

# Усередині Docker (Airflow) хост = dwh_postgres, локально = localhost
DWH_HOST = os.getenv('DWH_HOST', 'localhost')
DB_URL = f"postgresql://admin:adminpassword@{DWH_HOST}:5432/dating_dwh"


def load_data_to_dwh():
    engine = create_engine(DB_URL)
    tables = generate_all()
    save_to_data_lake(tables)

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw;"))

    for name, df in tables.items():
        print(f"Завантажуємо raw.{name} ({len(df)} рядків)...")
        # if_exists='replace' -> Full Load. CASCADE не потрібен: dbt-в'юхи
        # перестворюються на кожному dbt run.
        with engine.begin() as conn:
            conn.execute(text(f'DROP TABLE IF EXISTS raw."{name}" CASCADE;'))
        df.to_sql(name, engine, schema='raw', if_exists='replace', index=False)

    print("Усі дані успішно завантажено в схему 'raw'!")


if __name__ == '__main__':
    load_data_to_dwh()
