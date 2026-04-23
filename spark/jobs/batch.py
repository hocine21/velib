"""
Batch Vélib — lit le Parquet depuis MinIO (S3A) et écrit dans MongoDB.
Adapté du style : SparkSession + mongo-spark-connector + format("mongodb").
"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum, count, avg, min, max, round


MONGO_URI = "mongodb://mongoadmin:mongoadmin123@mongodb:27017/velib?authSource=admin"
S3A_INPUT = "s3a://velib-raw/batch/velib.parquet"


spark = SparkSession \
    .builder \
    .appName("VelibBatch") \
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

spark.sparkContext.setLogLevel("WARN")

# ── Lecture depuis MinIO ─────────────────────────────────────────────────────
velib = spark.read.parquet(S3A_INPUT)
velib.show()

print(f"Il y a {velib.count()} stations Vélib")


# ── Helper : écriture dans MongoDB ──────────────────────────────────────────
def save_to_mongo(df, collection):
    df.write \
        .format("mongodb") \
        .option("database", "velib") \
        .option("collection", collection) \
        .mode("overwrite") \
        .save()
    print(f"→ MongoDB : {collection}")


# ── Top 20 stations par vélos disponibles ───────────────────────────────────
top_stations = velib \
    .filter(col("is_installed") == "OUI") \
    .select("stationcode", "name", "numbikesavailable", "nom_arrondissement_communes") \
    .orderBy(col("numbikesavailable").cast("int").desc()) \
    .limit(20)

top_stations.show()
save_to_mongo(top_stations, "batch_top_stations")


# ── Capacité + taux de remplissage par commune ───────────────────────────────
capacity_commune = velib \
    .groupBy("nom_arrondissement_communes") \
    .agg(
        sum(col("capacity").cast("int")).alias("total_capacity"),
        sum(col("numbikesavailable").cast("int")).alias("total_bikes"),
    ) \
    .withColumn(
        "fill_rate",
        round(col("total_bikes") / col("total_capacity") * 100, 2),
    ) \
    .orderBy("nom_arrondissement_communes")

capacity_commune.show()
save_to_mongo(capacity_commune, "batch_capacity_commune")


# ── Vélos mécaniques vs électriques par commune ──────────────────────────────
bike_types = velib \
    .groupBy("nom_arrondissement_communes") \
    .agg(
        sum(col("mechanical").cast("int")).alias("mechanical"),
        sum(col("ebike").cast("int")).alias("ebike"),
    ) \
    .orderBy("nom_arrondissement_communes")

bike_types.show()
save_to_mongo(bike_types, "batch_bike_types")


# ── Stations hors service ────────────────────────────────────────────────────
out_of_service = velib \
    .filter(col("is_installed") != "OUI") \
    .select("stationcode", "name", "is_installed", "nom_arrondissement_communes")

out_of_service.show()
save_to_mongo(out_of_service, "batch_out_of_service")


# ── Stats globales capacité ──────────────────────────────────────────────────
capacity_stats = velib \
    .agg(
        min(col("capacity").cast("int")).alias("min_capacity"),
        max(col("capacity").cast("int")).alias("max_capacity"),
        round(avg(col("capacity").cast("int")), 2).alias("avg_capacity"),
        count("*").alias("total_stations"),
    )

capacity_stats.show()
save_to_mongo(capacity_stats, "batch_capacity_stats")


spark.stop()
