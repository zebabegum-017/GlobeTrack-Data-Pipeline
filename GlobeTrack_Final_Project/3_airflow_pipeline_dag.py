from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from datetime import datetime, timedelta

# --- 1. SET THE RULES (The Manager's Handbook) ---
# We tell Airflow to retry once if something fails, and to wait 5 minutes before retrying.
default_args = {
    'owner': 'globetrack_data_engineer',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 1),
    'email_on_failure': True, # Alerts CloudWatch if it breaks!
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# --- 2. CREATE THE SCHEDULE (The Alarm Clock) ---
# 'schedule_interval' tells it to run every single day at midnight automatically
dag = DAG(
    'globetrack_end_to_end_pipeline',
    default_args=default_args,
    description='Automated ETL and ML pipeline for GlobeTrack Logistics',
    schedule_interval=timedelta(days=1),
    catchup=False
)

# --- 3. DEFINE THE TASKS (The Checklist) ---

def start_pipeline():
    print("Starting the daily GlobeTrack Data Pipeline...")

# Task A: The starting line
task_start = PythonOperator(
    task_id='start_pipeline',
    python_callable=start_pipeline,
    dag=dag,
)

# Task B: Run the Python Ingestion Script (The Forklift)
task_ingest_s3 = BashOperator(
    task_id='ingest_raw_csv_to_s3',
    bash_command='python 1_data_ingestion.py',
    dag=dag,
)

# Task C: Trigger the AWS Glue Job to clean the data and enrich with Weather APIs
task_run_glue_etl = BashOperator(
    task_id='trigger_aws_glue_job',
    bash_command='aws glue start-job-run --job-name globetrack_csv_to_parquet_etl',
    dag=dag,
)

# Task D: Run the Machine Learning Anomaly Detector
task_run_ml_model = BashOperator(
    task_id='run_anomaly_detection',
    bash_command='python 2_ml_anomaly_detection.py',
    dag=dag,
)

# --- 4. SET THE ORDER (The Assembly Line) ---
# The '>>' arrows tell Airflow exactly what order to run the tasks in!
task_start >> task_ingest_s3 >> task_run_glue_etl >> task_run_ml_model