# dags/spark_transform.py
import os
import json
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Read config from environment (set by docker-compose / .env)
RAW_DATA_PATH = os.getenv("RAW_DATA_PATH", "/opt/airflow/data/raw")
PROCESSED_DATA_PATH = os.getenv("PROCESSED_DATA_PATH", "/opt/airflow/data/processed")
SPARK_MASTER_URL = os.getenv("SPARK_MASTER_URL", "spark://spark-master:7077")
APP_NAME = os.getenv("SPARK_APP_NAME", "imdb_etl_pipeline")

def run_spark_job():
    os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)
    raw_file = os.path.join(RAW_DATA_PATH, "imdb_top300_raw.json")

    # Build Spark session using the configured master URL
    spark = (
        SparkSession.builder
        .appName(APP_NAME)
        .master(SPARK_MASTER_URL)
        .getOrCreate()
    )

    # Basic check: file exists
    if not os.path.exists(raw_file):
        raise FileNotFoundError(f"Raw input not found: {raw_file}")

    # Read raw JSON (it is an array of objects)
    df = spark.read.option("multiLine", "true").json(raw_file)

    # Example transformation: select a few fields and deduplicate
    selected = df.select(
        col("imdbID").alias("imdb_id"),
        col("Title").alias("title"),
        col("Year").alias("year"),
        col("imdbRating").alias("imdb_rating"),
        col("Genre").alias("genre"),
    ).dropDuplicates(["imdb_id"])

    # Collect to driver and write out as pretty JSON (small dataset)
    out_path = os.path.join(PROCESSED_DATA_PATH, "imdb_top300_processed.json")
    rows = selected.toPandas().to_dict(orient="records")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=2)

    print(f"✅ Spark job finished. Processed output written to {out_path}")

    spark.stop()

if __name__ == "__main__":
    run_spark_job()
