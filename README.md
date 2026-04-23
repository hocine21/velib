# Vélib Pipeline — Big Data Île-de-France

Pipeline de traitement des données des stations Vélib avec Apache Spark, MongoDB et MinIO.

## Comment ça marche

```
velib.csv  ──►  Spark (ingest_csv)  ──►  MinIO (Parquet)
                                               │
                                    Spark Batch (batch.py)
                                               │
                                           MongoDB
                                               │
                                    Dashboard Django :8000

CityBikes API  ──►  Kafka  ──►  producer.py (polling 1/min)
CSV dans /opt/spark-data/  ──►  Spark Streaming  ──►  MongoDB + MinIO
```

## Prérequis

- Docker Desktop démarré
- Ports libres : `7077`, `8000`, `8080`, `8090`, `8091`, `9000`, `9001`, `9092`, `27017`

## Démarrage

### 1. Lancer tous les services

```bash
docker-compose up -d
```

Attendre ~20 secondes que tous les containers soient prêts.

### 2. Créer le bucket MinIO

```bash
docker exec spark-master python3 /opt/spark-jobs/setup.py
```

### 3. Charger le CSV dans MinIO

```bash
docker exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --deploy-mode client \
  /opt/spark-jobs/ingest_csv.py
```

### 4. Lancer le job batch (remplit MongoDB)

```bash
docker exec spark-master bash /opt/spark-jobs/submit_batch.sh
```

### 5. Vérifier que les données sont dans MongoDB

```bash
docker exec mongodb mongosh velib --quiet --eval "
  print('top_stations:', db.batch_top_stations.countDocuments());
  print('communes:    ', db.batch_capacity_commune.countDocuments());
  print('stats:       ', db.batch_capacity_stats.countDocuments());
"
```

### 6. (Optionnel) Streaming temps réel

Dans un terminal dédié :

```bash
# Producer : interroge l'API CityBikes toutes les 60s et envoie dans Kafka
docker exec spark-master python3 /opt/spark-jobs/producer.py
```

Dans un autre terminal dédié :

```bash
# Streaming : lit les CSV du répertoire surveillé et écrit dans MongoDB + MinIO
docker exec spark-master bash /opt/spark-jobs/submit_streaming.sh
```

## Interfaces web

| Interface     | URL                       |
|---------------|---------------------------|
| Dashboard     | http://localhost:8000     |
| MinIO Console | http://localhost:9001     |
| Spark UI      | http://localhost:8090     |
| Kafka UI      | http://localhost:8080     |

Identifiants MinIO : `minioadmin` / `minioadmin123`

## Collections MongoDB (base `velib`)

| Collection                 | Contenu                                       | Nb documents |
|----------------------------|-----------------------------------------------|--------------|
| `batch_top_stations`       | Top 20 stations par vélos disponibles         | 20           |
| `batch_capacity_commune`   | Capacité totale et taux de remplissage/commune| 69           |
| `batch_bike_types`         | Vélos mécaniques vs électriques par commune   | 69           |
| `batch_out_of_service`     | Stations hors service                         | 3            |
| `batch_capacity_stats`     | Stats globales (min/max/moyenne capacité)     | 1            |
| `streaming_availability`   | Disponibilités temps réel (avec timestamp)    | variable     |

## Structure du projet

```
velib-pipeline/
├── docker-compose.yml
├── mongo-init/
│   └── init.js                  # Création des collections et index MongoDB
├── spark/
│   ├── Dockerfile
│   ├── conf/spark-defaults.conf # Config Spark + connexion MinIO
│   └── jobs/
│       ├── setup.py             # Création du bucket MinIO
│       ├── ingest_csv.py        # CSV → MinIO Parquet
│       ├── batch.py             # MinIO Parquet → MongoDB (5 collections)
│       ├── streaming.py         # CSV streaming → MongoDB + archive MinIO
│       ├── producer.py          # CityBikes API → Kafka
│       ├── submit_batch.sh      # Lance batch.py via spark-submit
│       └── submit_streaming.sh  # Lance streaming.py via spark-submit
├── app/
│   └── velib.csv                # Dataset source (1511 stations)
└── dashboard/
    └── velib_app/               # Dashboard Django (port 8000)
```

## Arrêt

```bash
# Arrêter les containers (données conservées)
docker-compose down

# Reset complet (supprime toutes les données)
docker-compose down -v
```
