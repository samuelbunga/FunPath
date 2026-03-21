# FunPath

An interactive pathfinding algorithm visualizer built on real-world road networks. Enter two locations, pick an algorithm, and see the shortest path drawn on a live map.

## Running Locally

### Prerequisites
- Docker

Build and run the backend image:

```bash
cd backend
docker build -t funpath-backend .
docker run -p 8000:8000 funpath-backend
```

Then start the frontend separately:

```bash
npm install
npm run dev
```

## Running Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```