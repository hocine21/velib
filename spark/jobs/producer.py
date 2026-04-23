"""Kafka producer — récupère l'API CityBikes Vélib toutes les 60 secondes."""
import json
import time
import requests
from kafka import KafkaProducer

API_URL = "https://api.citybik.es/v2/networks/velib"
KAFKA_BROKER = "kafka:9092"
TOPIC = "velib-stations"
INTERVAL = 60


def fetch_stations():
    resp = requests.get(API_URL, timeout=10)
    resp.raise_for_status()
    return resp.json()["network"]["stations"]


def main():
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )
    print(f"Kafka producer démarré → topic '{TOPIC}'")
    while True:
        try:
            stations = fetch_stations()
            for station in stations:
                producer.send(TOPIC, value=station)
            producer.flush()
            print(f"[OK] {len(stations)} stations envoyées")
        except Exception as e:
            print(f"[ERREUR] {e}")
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
