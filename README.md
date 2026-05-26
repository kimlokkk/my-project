# Shortest Route Finder API

This project is a backend REST API for an oil delivery dispatch system. It helps dispatchers find the shortest road route between the central depot and a customer, check whether a customer is reachable, list locations with their direct road connections, and log delivery departures and arrivals.

The road network is represented as a weighted bidirectional graph, where locations are nodes and roads are edges. The shortest route is calculated using Dijkstra's Algorithm with `distance_km` as the edge weight.

---

## Tech Stack

- Python
- FastAPI
- SQLite
- Raw SQL, without ORM

FastAPI was used because it is lightweight, easy to structure, and provides automatic API documentation through Swagger UI. SQLite was used because the provided database file is already pre-seeded and required by the assessment.

---

## Project Structure

```text
my-project/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── graph.py
│   └── algorithm.py
├── delivery.db
├── requirements.txt
├── requests.http
└── README.md