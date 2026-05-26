# Shortest Route Finder API

This project is a backend REST API for an oil delivery dispatch system
The system allows a dispatcher to find the shortest road route between a central depot and a customer, check whether a customer is reachable, list all locations with their direct road connections, and manage delivery departure/arrival records.

The road network is represented as a weighted bidirectional graph, where:

- Locations are nodes
- Roads are edges
- `distance_km` is the edge weight

---

## 1. Language, Framework, and Reason

### Language Used

Python

### Framework Used

FastAPI

### Database

SQLite

### Why Python and FastAPI?

Python was chosen because it is simple, readable, and suitable for implementing graph algorithms such as Dijkstra's Algorithm.

FastAPI was chosen because it is lightweight, easy to structure, and provides automatic API documentation through Swagger UI. This makes it easier to test the endpoints during development.

SQLite was used because the assessment provides a pre-seeded `delivery.db` file and requires SQLite only.

No ORM is used in this project. All database operations are written using raw SQL through Python's built-in `sqlite3` module.

---

## 2. Project Structure

```text
my-project/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── graph.py
│   └── algorithm.py
├── delivery.db
├── README.md
├── requirements.txt
└── requests.http
```

### File Description

| File | Description |
|---|---|
| `app/main.py` | FastAPI application and API routes |
| `app/database.py` | Raw SQL database access functions |
| `app/graph.py` | Builds the in-memory graph from the database |
| `app/algorithm.py` | Contains Dijkstra's Algorithm |
| `delivery.db` | Provided SQLite database |
| `requirements.txt` | Python dependencies |
| `requests.http` | Sample API requests |

---

## 3. How to Install Dependencies and Start the Server

### Step 1: Clone or Extract the Project

If using GitHub:

```bash
git clone <your-repository-url>
cd my-project
```

If using a zip file, extract the zip and open the project folder.

---

### Step 2: Create a Virtual Environment

#### Windows PowerShell

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

The `requirements.txt` file should contain:

```txt
fastapi
uvicorn
pydantic
```

SQLite does not need to be installed through pip because Python already includes SQLite support through the built-in `sqlite3` module.

---

### Step 4: Ensure the Database File Exists

Make sure the provided database file is placed in the project root folder:

```text
my-project/delivery.db
```

Correct structure:

```text
my-project/
├── app/
├── delivery.db
├── README.md
└── requirements.txt
```

---

### Step 5: Start the Server

Run this command from the project root folder:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

---

## 4. How the Algorithm Works

The road network is stored in the database as locations and roads.

The application first loads the roads from the database and converts them into an in-memory graph using an adjacency list.

Example graph:

```python
{
    1: [(2, 12.5), (3, 18.2)],
    2: [(1, 12.5), (6, 14.1)],
    3: [(1, 18.2)]
}
```

Each key is a location ID.

Each value is a list of direct road connections. Each connection contains:

```text
(destination_location_id, distance_km)
```

Roads are treated as bidirectional. If the database has a road from location `1` to location `2`, the system also allows travel from location `2` to location `1`.

The shortest route is calculated using Dijkstra's Algorithm.

In plain English:

1. The algorithm starts at the source location.
2. The starting location distance is set to `0`.
3. All other locations are initially treated as unknown or infinitely far away.
4. The algorithm always checks the nearest known location first.
5. For each connected road, it checks whether the route through the current location is shorter than the previously known route.
6. If a shorter route is found, the distance and previous location are updated.
7. Once the destination is reached, the system rebuilds the path by following the previous locations.
8. If the destination cannot be reached, the algorithm returns `None`.

---

## 5. API Endpoints

### Required Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/route?from=<id>&to=<id>` | Find the shortest route between two locations |
| GET | `/locations` | List all locations with direct road count |
| POST | `/deliveries` | Log a new delivery departure |
| PATCH | `/deliveries/{id}/status` | Mark a delivery as arrived |

### Optional Endpoints Implemented

| Method | Endpoint | Description |
|---|---|---|
| GET | `/locations/unreachable` | List customer locations unreachable from the depot |
| GET | `/deliveries/summary` | Show delivery summary per customer |

---

## 6. Example Curl Commands for Required Endpoints

### 1. GET `/route?from=<id>&to=<id>`

Find the shortest route between two locations.

#### Reachable Route Example

```bash
curl -X GET "http://127.0.0.1:8000/route?from=1&to=7"
```

Example response:

```json
{
  "from": {
    "id": 1,
    "name": "Central Depot"
  },
  "to": {
    "id": 7,
    "name": "Petronas Cyberjaya"
  },
  "path": [
    {
      "id": 1,
      "name": "Central Depot"
    },
    {
      "id": 3,
      "name": "Shell Subang Jaya"
    },
    {
      "id": 7,
      "name": "Petronas Cyberjaya"
    }
  ],
  "total_distance_km": 40.5,
  "reachable": true
}
```

#### Unreachable Route Example

```bash
curl -X GET "http://127.0.0.1:8000/route?from=1&to=11"
```

Example response:

```json
{
  "from": {
    "id": 1,
    "name": "Central Depot"
  },
  "to": {
    "id": 11,
    "name": "Remote Bukit Tinggi Station"
  },
  "path": [],
  "total_distance_km": null,
  "reachable": false
}
```

---

### 2. GET `/locations`

Return all locations with their type and number of direct road connections.

```bash
curl -X GET "http://127.0.0.1:8000/locations"
```

Example response:

```json
[
  {
    "id": 1,
    "name": "Central Depot",
    "type": "depot",
    "road_count": 3
  },
  {
    "id": 2,
    "name": "Petronas Ara Damansara",
    "type": "customer",
    "road_count": 3
  },
  {
    "id": 11,
    "name": "Remote Bukit Tinggi Station",
    "type": "customer",
    "road_count": 0
  }
]
```

---

### 3. POST `/deliveries`

Log a new delivery departure.

Validation rules:

- `customer_id` must exist.
- `customer_id` must be a customer, not a depot.
- Customer must be reachable from the depot.
- `truck_plate` must be a non-empty string.

```bash
curl -X POST "http://127.0.0.1:8000/deliveries" \
  -H "Content-Type: application/json" \
  -d "{\"customer_id\": 7, \"truck_plate\": \"WB5678C\"}"
```

Example request body:

```json
{
  "customer_id": 7,
  "truck_plate": "WB5678C"
}
```

Example response:

```json
{
  "id": 1,
  "customer_id": 7,
  "truck_plate": "WB5678C",
  "status": "departed",
  "departed_at": "2026-05-26 09:13:16",
  "arrived_at": null
}
```

---

### 4. PATCH `/deliveries/{id}/status`

Mark a delivery as arrived.

Only this status transition is valid:

```text
departed → arrived
```

```bash
curl -X PATCH "http://127.0.0.1:8000/deliveries/1/status" \
  -H "Content-Type: application/json" \
  -d "{\"status\": \"arrived\"}"
```

Example request body:

```json
{
  "status": "arrived"
}
```

Example response:

```json
{
  "id": 1,
  "customer_id": 7,
  "truck_plate": "WB5678C",
  "status": "arrived",
  "departed_at": "2026-05-26 09:13:16",
  "arrived_at": "2026-05-26 09:25:00"
}
```

If the delivery is already arrived or the transition is invalid, the API returns HTTP `422`.

Example:

```json
{
  "detail": "Invalid status transition"
}
```

---

## 7. Optional Endpoint Curl Commands

### GET `/locations/unreachable`

Returns all customer locations that cannot be reached from the depot.

```bash
curl -X GET "http://127.0.0.1:8000/locations/unreachable"
```

---

### GET `/deliveries/summary`

Returns delivery summary per customer using a single SQL aggregation query.

```bash
curl -X GET "http://127.0.0.1:8000/deliveries/summary"
```

---

## 8. Error Handling

### Missing or Invalid Route Parameters

If `from` or `to` is missing or invalid, the API returns an error response.

### Location Not Found

If either location ID does not exist, the API returns HTTP `404`.

### Unreachable Customer

If a customer cannot be reached from the depot, the route response will return:

```json
{
  "path": [],
  "total_distance_km": null,
  "reachable": false
}
```

For delivery creation, unreachable customers are rejected with HTTP `400`.

### Invalid Delivery Status Transition

Only `departed → arrived` is allowed. Any other transition returns HTTP `422`.

-