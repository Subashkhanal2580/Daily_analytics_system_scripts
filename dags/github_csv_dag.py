from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import pandas as pd
from dags.utilities.csv_fetcher import fetch_github_csv_files

# wrapper function for first task

repo_owner = "Subashkhanal2580"
repo_name = "Daily_Analytics_System"
branch = "main"

def fetch_and_push_csv(**kwargs):
    df = fetch_github_csv_files(repo_owner, repo_name, branch)
    json_str = df.to_json()
    kwargs['ti'].xcom_push(key='csv_data', value=json_str)

def process_csv_data(**kwargs):
    json_str = kwargs['ti'].xcom_pull(task_ids='fetch_csv_file', key='csv_data')
    df = pd.read_json(json_str)
    print(df.head())

default_args={
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 10, 1),
    'retries': 1
}

with DAG(
    'github_csv_dag',
    default_args=default_args,
    description='A DAG to fetch CSV files from a GitHub repository',
    schedule='@daily',
    catchup=False
)as dag:
    
    fetch_csv_file=PythonOperator(
        task_id='fetch_csv_file',
        python_callable=fetch_and_push_csv
    )

    process_csv=PythonOperator(
        task_id='process_csv',
        python_callable=process_csv_data
    )

    fetch_csv_file >> process_csv