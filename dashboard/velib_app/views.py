import json
from django.http import JsonResponse
from django.shortcuts import render
from .mongo import get_db


def dashboard(request):
    return render(request, "velib_app/dashboard.html")


def api_stats(request):
    try:
        db = get_db()
        stats = db.batch_capacity_stats.find_one({}, {"_id": 0}) or {}
        out_of_service_count = db.batch_out_of_service.count_documents({})
        total_stations = stats.get("total_stations", 0)
        return JsonResponse({
            "total_stations": total_stations,
            "out_of_service": out_of_service_count,
            "min_capacity": stats.get("min_capacity", 0),
            "max_capacity": stats.get("max_capacity", 0),
            "avg_capacity": round(stats.get("avg_capacity", 0), 1),
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def api_top_stations(request):
    try:
        db = get_db()
        docs = list(db.batch_top_stations.find({}, {"_id": 0}).sort("numbikesavailable", -1).limit(20))
        return JsonResponse({
            "labels": [d.get("name", "") for d in docs],
            "values": [d.get("numbikesavailable", 0) for d in docs],
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def api_capacity_commune(request):
    try:
        db = get_db()
        docs = list(db.batch_capacity_commune.find({}, {"_id": 0}).sort("fill_rate", -1).limit(25))
        return JsonResponse({
            "labels": [d.get("nom_arrondissement_communes", "") for d in docs],
            "fill_rate": [round(d.get("fill_rate", 0), 1) for d in docs],
            "total_bikes": [d.get("total_bikes", 0) for d in docs],
            "total_capacity": [d.get("total_capacity", 0) for d in docs],
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def api_bike_types(request):
    try:
        db = get_db()
        docs = list(db.batch_bike_types.find({}, {"_id": 0}).limit(15))
        return JsonResponse({
            "labels": [d.get("nom_arrondissement_communes", "") for d in docs],
            "mechanical": [d.get("mechanical", 0) for d in docs],
            "ebike": [d.get("ebike", 0) for d in docs],
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def api_out_of_service(request):
    try:
        db = get_db()
        docs = list(db.batch_out_of_service.find({}, {"_id": 0}).limit(50))
        return JsonResponse({"stations": docs})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def api_streaming(request):
    try:
        db = get_db()
        pipeline = [
            {"$sort": {"timestamp": -1}},
            {"$group": {
                "_id": "$name",
                "name": {"$first": "$name"},
                "numbikesavailable": {"$first": "$numbikesavailable"},
                "capacity": {"$first": "$capacity"},
                "timestamp": {"$first": "$timestamp"},
            }},
            {"$sort": {"numbikesavailable": -1}},
            {"$limit": 20},
            {"$project": {"_id": 0}},
        ]
        docs = list(db.streaming_availability.aggregate(pipeline))
        for d in docs:
            if "timestamp" in d and hasattr(d["timestamp"], "isoformat"):
                d["timestamp"] = d["timestamp"].isoformat()
        return JsonResponse({"stations": docs})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
