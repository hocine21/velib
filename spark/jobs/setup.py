"""Create the MinIO bucket required by the pipeline."""
from minio import Minio
from minio.error import S3Error

MINIO_ENDPOINT = "minio:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin123"
BUCKET = "velib-raw"


def main():
    client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )
    try:
        if not client.bucket_exists(BUCKET):
            client.make_bucket(BUCKET)
            print(f"Bucket '{BUCKET}' created.")
        else:
            print(f"Bucket '{BUCKET}' already exists.")
    except S3Error as e:
        print(f"MinIO error: {e}")
        raise


if __name__ == "__main__":
    main()
