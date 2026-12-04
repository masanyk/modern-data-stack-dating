"""
ЛР3. Оркестрація ELT-конвеєра дейтинг-сервісу в Apache Airflow.

extract_and_load_raw_data -> dbt_run_transformations -> dbt_test_data_quality
"""
import os
import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

# Шлях до скриптів ЛР1, щоб Python знайшов модулі
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'scripts')))
from load_to_dwh import load_data_to_dwh  # noqa: E402

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,                         # одна повторна спроба при збої
    'retry_delay': timedelta(minutes=5),
}

# Шляхи до dbt-проєкту всередині контейнера Airflow
DBT_PROJECT_DIR = '/opt/airflow/dating_dbt'
DBT_PROFILES_DIR = '/opt/airflow/dating_dbt'
DBT_FLAGS = f'--project-dir {DBT_PROJECT_DIR} --profiles-dir {DBT_PROFILES_DIR}'

with DAG(
    'dating_elt_pipeline',
    default_args=default_args,
    description='Щоденний ELT-конвеєр даних дейтинг-сервісу',
    schedule_interval='@daily',
    catchup=False,
    tags=['tsd', 'variant_16'],
) as dag:

    # Task 1: Extract & Load (ЛР1)
    extract_load_task = PythonOperator(
        task_id='extract_and_load_raw_data',
        python_callable=load_data_to_dwh,
    )

    # Task 2: Transform — dbt run (ЛР2)
    dbt_run_task = BashOperator(
        task_id='dbt_run_transformations',
        bash_command=f'dbt run {DBT_FLAGS}',
    )

    # Task 3: Data Quality Gate — dbt test (додаткове завдання ЛР3)
    dbt_test_task = BashOperator(
        task_id='dbt_test_data_quality',
        bash_command=f'dbt test {DBT_FLAGS}',
    )

    extract_load_task >> dbt_run_task >> dbt_test_task
