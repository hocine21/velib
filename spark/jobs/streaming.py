"""
Streaming Vélib — lit un répertoire CSV en continu → MongoDB + archive MinIO.
Adapté du style : SparkSession + mongo-spark-connector + foreachBatch.
"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *


MONGO_URI = "mongodb://mongoadmin:mongoadmin123@mongodb:27017/velib?authSource=admin"
CSV_INPUT_DIR = "/opt/spark-data/"        # répertoire surveillé (fichiers déposés ici)
S3A_ARCHIVE = "s3a://velib-raw/streaming/"


spark = SparkSession \
    .builder \
    .appName("VelibStreaming") \
    .master("spark://spark-master:7077") \
    .config("spark.mongodb.read.connection.uri", MONGO_URI) \
    .config("spark.mongodb.write.connection.uri", MONGO_URI) \
    .config("spark.jars.packages", "org.mongodb.spark:mongo-spark-connector_2.12:10.3.0") \
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
    .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
    .config("spark.hadoop.fs.s3a.secret.key", "minioadmin123") \
    .config("spark.hadoop.fs.s3a.path.style.access", "true") \
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false") \
    .getOrCreate()

spark.sql("set spark.sql.streaming.schemaInference=true")
spark.sparkContext.setLogLevel("WARN")


# ── Lecture streaming depuis le répertoire monté ─────────────────────────────
streamDf = spark \
    .readStream \
    .option("delimiter", ";") \
    .option("header", "true") \
    .csv(CSV_INPUT_DIR) \
    .withColumn("timestamp", current_timestamp())

print(streamDf.isStreaming)


# ── Vue temporaire pour SQL ──────────────────────────────────────────────────
streamDf.createOrReplaceTempView("tempdf")

# Stations sans vélos disponibles
dfclean = spark.sql(
    "SELECT name, numbikesavailable FROM tempdf WHERE numbikesavailable == '0'"
)

dfclean \
    .writeStream \
    .outputMode("append") \
    .format("console") \
    .start()


# ── Agrégation : vélos disponibles par station ───────────────────────────────
df1 = streamDf \
    .groupBy("name") \
    .agg(sum("numbikesavailable").alias("sum_bikes"))

df1 \
    .writeStream \
    .outputMode("complete") \
    .format("console") \
    .start()


# ── Écriture dans MongoDB + archive MinIO ────────────────────────────────────
def write_batch(batch_df, batch_id):
    # MongoDB
    batch_df.write \
        .format("mongodb") \
        .option("database", "velib") \
        .option("collection", "streaming_availability") \
        .mode("append") \
        .save()

    # Archive JSON dans MinIO
    batch_df.write \
        .mode("append") \
        .json(f"{S3A_ARCHIVE}batch_{batch_id}/")


streamDf \
    .writeStream \
    .foreachBatch(write_batch) \
    .option("checkpointLocation", "/tmp/checkpoint_velib_streaming") \
    .start() \
    .awaitTermination()
