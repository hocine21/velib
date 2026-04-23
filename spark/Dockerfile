FROM apache/spark:3.5.0

USER root

# Versions
ENV HADOOP_AWS_VERSION=3.3.4
ENV AWS_SDK_VERSION=1.12.262
ENV MONGO_SPARK_VERSION=10.3.0

# ── JARs S3A (connecteur MinIO) ──────────────────────────────────────────────
RUN curl -fsSL \
    "https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/${HADOOP_AWS_VERSION}/hadoop-aws-${HADOOP_AWS_VERSION}.jar" \
    -o /opt/spark/jars/hadoop-aws-${HADOOP_AWS_VERSION}.jar && \
    curl -fsSL \
    "https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/${AWS_SDK_VERSION}/aws-java-sdk-bundle-${AWS_SDK_VERSION}.jar" \
    -o /opt/spark/jars/aws-java-sdk-bundle-${AWS_SDK_VERSION}.jar

# ── JAR MongoDB Spark Connector ──────────────────────────────────────────────
RUN curl -fsSL \
    "https://repo1.maven.org/maven2/org/mongodb/spark/mongo-spark-connector_2.12/${MONGO_SPARK_VERSION}/mongo-spark-connector_2.12-${MONGO_SPARK_VERSION}-all.jar" \
    -o /opt/spark/jars/mongo-spark-connector_2.12-${MONGO_SPARK_VERSION}.jar

# ── Dépendances Python des jobs ───────────────────────────────────────────────
RUN pip install --no-cache-dir pymongo==4.6.3 minio==7.2.5 requests==2.31.0 kafka-python==2.0.2

USER spark
