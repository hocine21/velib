// init.js — Initialisation MongoDB au premier démarrage du conteneur.
// Exécuté automatiquement par le point d'entrée Docker de mongo:6.0.
// Aucune authentification requise (bloc environment commenté dans docker-compose).

// Sélection (ou création) de la base "velib"
db = db.getSiblingDB("velib");

// ── Collections batch ──────────────────────────────────────────────────────────

// Top 20 stations par vélos disponibles
db.createCollection("batch_top_stations");
db.batch_top_stations.createIndex({ name: 1 });
db.batch_top_stations.createIndex({ numbikesavailable: -1 });

// Capacité totale et taux de remplissage par commune
db.createCollection("batch_capacity_commune");
db.batch_capacity_commune.createIndex({ nom_arrondissement_communes: 1 });

// Répartition mechanical vs ebike par commune
db.createCollection("batch_bike_types");
db.batch_bike_types.createIndex({ nom_arrondissement_communes: 1 });

// Stations hors service
db.createCollection("batch_out_of_service");
db.batch_out_of_service.createIndex({ name: 1 });

// Statistiques globales sur la capacité
db.createCollection("batch_capacity_stats");

// ── Collection streaming ───────────────────────────────────────────────────────

// Disponibilités en temps réel (une entrée par station par micro-batch)
db.createCollection("streaming_availability");
db.streaming_availability.createIndex({ name: 1 });
db.streaming_availability.createIndex({ timestamp: -1 });
// Index composé pour requêtes par station et période
db.streaming_availability.createIndex({ name: 1, timestamp: -1 });

// ── Confirmation ───────────────────────────────────────────────────────────────

print("Base 'velib' initialisée avec succès.");
print("Collections : batch_top_stations, batch_capacity_commune, batch_bike_types,");
print("              batch_out_of_service, batch_capacity_stats, streaming_availability.");
