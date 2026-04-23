#!/bin/bash
set -e

/opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --deploy-mode client \
  /opt/spark-jobs/streaming.py
