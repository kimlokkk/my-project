import heapq


def shortest_path(graph, start_id, end_id):
    if start_id not in graph or end_id not in graph:
        return None
    
    distances = {}
    previous = {}

    for node in graph:
        distances[node] = float("inf")
        previous[node] = None

    distances[start_id] = 0

    queue = [(0, start_id)]

    while queue:
        current_distance, current_node = heapq.heappop(queue)

        if current_distance > distances[current_node]:
            continue

        if current_node == end_id:
            break

        for neighbour, distance in graph[current_node]:
            new_distance = current_distance + distance

            if new_distance < distances[neighbour]:
                distances[neighbour] = new_distance
                previous[neighbour] = current_node
                heapq.heappush(queue, (new_distance, neighbour))

    if distances[end_id] == float("inf"):
        return None

    path = []
    current = end_id

    while current is not None:
        path.append(current)
        current = previous[current]

    path.reverse()

    return path, distances[end_id]