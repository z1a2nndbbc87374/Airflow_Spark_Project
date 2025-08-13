# dags/spark_etl_dag.py
import os
import json
import requests
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from google.cloud import storage
from dotenv import load_dotenv

load_dotenv()

# Environment variables
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
RAW_DATA_PATH = os.getenv("RAW_DATA_PATH", "/opt/airflow/data/raw")
PROCESSED_DATA_PATH = os.getenv("PROCESSED_DATA_PATH", "/opt/airflow/data/processed")
GCP_BUCKET_NAME = os.getenv("GCP_BUCKET_NAME")
GCP_CREDENTIALS_JSON = os.getenv("GCP_CREDENTIALS_JSON")
SPARK_MASTER_URL = os.getenv("SPARK_MASTER_URL", "spark://spark-master:7077")

def scrape_imdb_top300():
    """Scrape sample IMDb movie data from OMDB API."""
    os.makedirs(RAW_DATA_PATH, exist_ok=True)
    movie_list = []

    # Sample top IMDb IDs — replace with full scraper later
    top_movie_ids = ["tt0111161", "tt0068646", "tt0468569"]

    for imdb_id in top_movie_ids:
        url = f"http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_API_KEY}"
        r = requests.get(url, timeout=15)
        if r.ok and r.json().get("Response") == "True":
            movie_list.append(r.json())

    out_path = os.path.join(RAW_DATA_PATH, "imdb_top300_raw.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(movie_list, fh, ensure_ascii=False, indent=2)

    print(f"✅ Saved raw data to {out_path}")

def upload_to_gcp():
    """Upload processed data to GCP bucket."""
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GCP_CREDENTIALS_JSON
    client = storage.Client()
    bucket = client.bucket(GCP_BUCKET_NAME)

    local_file = os.path.join(PROCESSED_DATA_PATH, "imdb_top300_processed.json")
    blob = bucket.blob("imdb_top300_processed.json")
    blob.upload_from_filename(local_file)

    print(f"✅ Uploaded to GCS: {blob.name}")

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2025, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="imdb_etl_pipeline",
    default_args=default_args,
    schedule_interval="0 */2 * * *",  # every 2 hours
    catchup=False,
) as dag:

    # Task 1 — Scrape raw data
    t1 = PythonOperator(
        task_id="scrape_omdb_data",
        python_callable=scrape_imdb_top300,
    )

    # Task 2 — Spark transformation
    # We execute spark-submit inside the spark-master container (docker exec).
    # Ensure docker.sock is mounted into the airflow container so this works.
    spark_cmd = (
        "docker exec spark-master "
        "/opt/bitnami/spark/bin/spark-submit "
        f"--master {SPARK_MASTER_URL} "
        "--deploy-mode client "
        "/opt/airflow/dags/spark_transform.py"
    )

    t2 = BashOperator(
        task_id="spark_transform",
        bash_command=spark_cmd,
    )

    # Task 3 — Upload to GCP
    t3 = PythonOperator(
        task_id="upload_to_gcp",
        python_callable=upload_to_gcp,
    )

    # Task order
    t1 >> t2 >> t3
