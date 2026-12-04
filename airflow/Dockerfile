FROM apache/airflow:2.10.5-python3.11
# dbt та бібліотеки для генератора даних усередині контейнера Airflow
RUN pip install --no-cache-dir "dbt-postgres==1.10.*" pandas Faker pyarrow psycopg2-binary
