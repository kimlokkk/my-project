from fastapi import FastAPI, HTTPException, Query
from app.database import get_all_locations, get_location, get_roads, create_delivery, get_delivery, mark_delivery_arrived, get_delivery_summary
from app.graph import build_graph
from app.algorithm import shortest_path
from pydantic import BaseModel

class DeliveryCreate(BaseModel):
    customer_id: int
    truck_plate: str

class DeliveryStatusUpdate(BaseModel):
    status: str

app = FastAPI(
    title="Shortest Route Finder API",
    description="Backend API for oil delivery dispatch system",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message":"Shortest Router Finder API is running"
    }

@app.get("/locations")
def locations():
    locations = get_all_locations()
    graph = build_graph()

    result = []

    for location in locations:
        location_id = location["id"]

        result.append({
            "id": location_id,
            "name": location["name"],
            "type": location["type"],
            "road_count": len(graph[location_id])
        })

    return result

@app.get("/locations/{location_id}")
def location_details(location_id: int):
    location = get_location(location_id)

    if location is None:
        raise HTTPException(
            status_code=404,
            detail="Location not found"
        )
    
    return location

@app.get("/roads")
def roads():
    roads = get_roads()

    return roads

@app.get("/debug/graph")
def debug_graph():
    return build_graph()

@app.get("/debug/dijkstra")
def debug_dijkstra():
    graph = build_graph()
    result = shortest_path(graph, 1, 11)

    return {
        "result": result
    }

@app.get("/route")
def get_route(
    from_id: int = Query(..., alias="from"),
    to_id: int = Query(..., alias="to")
):
    
    from_location = get_location(from_id)

    if from_location is None:
        raise HTTPException(
            status_code=404,
            detail="Starting location not found"
        )
    
    to_location = get_location(to_id)

    if to_location is None:
        raise HTTPException(
            status_code=404,
            detail="Destination not found"
        )
    
    graph = build_graph()

    result = shortest_path(graph, from_id, to_id)

    if result is None:
        return{
            "from": {
                "id": from_location["id"],
                "name": from_location["name"]
            },
            "to": {
                "id": to_location["id"],
                "name": to_location["name"]
            },
            "path": [],
            "total_distance_km": None,
            "reachable": False
        }
    
    path_ids, total_distance = result

    path = []

    for location_id in path_ids:
        location = get_location(location_id)
        path.append({
            "id": location["id"],
            "name": location["name"]
        })

    return{
        "from": {
            "id": from_location["id"],
            "name": from_location["name"]
        },
        "to": {
            "id": to_location["id"],
            "name": to_location["name"]
        },
        "path": path,
        "total_distance_km": total_distance,
        "reachable": True
    }

@app.post("/deliveries", status_code=201)
def post_delivery(delivery: DeliveryCreate):
    if delivery.truck_plate.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Truck plate is required"
        )

    customer = get_location(delivery.customer_id)

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="Customer does not exist"
        )

    if customer["type"] != "customer":
        raise HTTPException(
            status_code=400,
            detail="Location must be a customer, not depot"
        )

    depot_id = 1
    graph = build_graph()
    route_result = shortest_path(graph, depot_id, delivery.customer_id)

    if route_result is None:
        raise HTTPException(
            status_code=400,
            detail="Customer is unreachable from depot"
        )

    created_delivery = create_delivery(
        delivery.customer_id,
        delivery.truck_plate
    )

    return created_delivery

@app.patch("/deliveries/{delivery_id}/status")
def update_delivery_status(delivery_id: int, request: DeliveryStatusUpdate):
    delivery = get_delivery(delivery_id)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail="Delivery not found"
        )

    if request.status != "arrived":
        raise HTTPException(
            status_code=422,
            detail="Only status 'arrived' is allowed"
        )

    if delivery["status"] != "departed":
        raise HTTPException(
            status_code=422,
            detail="Invalid status transition"
        )

    updated_delivery = mark_delivery_arrived(delivery_id)

    return updated_delivery

@app.get("/locations/unreachable")
def get_unreachable_locations():
    locations = get_all_locations()
    graph = build_graph()

    depot_id = 1
    unreachable_locations = []

    for location in locations:
        if location["type"] == "customer":
            result = shortest_path(graph, depot_id, location["id"])

            if result is None:
                unreachable_locations.append({
                    "id": location["id"],
                    "name": location["name"],
                    "type": location["type"]
                })

    return unreachable_locations

@app.get("/deliveries/summary")
def deliveries_summary():
    return get_delivery_summary()