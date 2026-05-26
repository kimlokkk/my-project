from app.database import get_all_locations, get_roads

def build_graph():
    roads = get_roads()
    locations = get_all_locations()
    graph = {}

    for location in locations:
        location_id = location["id"]
        
        graph[location_id] = []

    for road in roads:
        from_id = road["from_id"]
        to_id = road["to_id"]
        distance = road["distance_km"]

        graph[from_id].append((to_id, distance))
        graph[to_id].append((from_id, distance))

    return graph