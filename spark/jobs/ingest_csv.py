"""Load velib.csv from local mount into MinIO as Parquet (s3a://velib-raw/batch/)."""
from pyspark.sql import SparkSession


CSV_PATH = "/opt/spark-data/velib.csv"
S3A_OUTPUT = "s3a://velib-raw/batch/velib.parquet"


def main():
    spark = (
        SparkSession.builder
        .appName("VelibIngestCSV")
        .getOrCreate()
    )

    df = (
        spark.read
        .option("header", "true")
        .option("delimiter", ";")
        .option("inferSchema", "true")
        .csv(CSV_PATH)
    )

    df.write.mode("overwrite").parquet(S3A_OUTPUT)
    print(f"Ingested {df.count()} rows → {S3A_OUTPUT}")
    spark.stop()


if __name__ == "__main__":
    main()
