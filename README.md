# Asynchronous Financial Event-Driven Backend API Pipeline

An enterprise-grade, asynchronous backend architectural framework engineered to process micro-batched real-time financial market sentiment analytics. 

## Architectural Design Overview
- **Asynchronous Task Architecture**: Offloads heavy Transformer inference tasks from the client web thread to decoupled background queues using Celery and a Redis caching message broker. Ensures sub-2ms web endpoint responses.
- **Relational Object Mapping**: Uses SQLAlchemy ORM schemas to structure an automated persistence data layer inside SQLite.
- **Deep Learning Inference**: Employs a pre-warmed Hugging Face DistilBERT pipeline optimized for streaming natural language processing (NLP).

## Technology Stack
- **Languages & Core Platforms**: Python 3.13
- **Web Layer**: FastAPI, Uvicorn
- **Distributed Queue Infrastructure**: Celery, Redis Broker
- **Database Engine**: SQLAlchemy, SQLite 3
- **Machine Learning Core**: PyTorch, Hugging Face Transformers (DistilBERT)

## 🚀 Production Deployment & Orchestration

Because this platform is fully containerized across a 4-service microservice topology, you do not need to install dependencies, databases, or language runtimes natively on your machine. 

Ensure Docker Desktop is running, then execute this single command to clean-start and orchestrate the entire network infrastructure cluster:

```bash
docker compose down --volumes && docker compose up --build
```

This single command automatically compiles, links, and builds:
1. **Redis message broker** running natively on port `6379`.
2. **FastAPI REST gateway server** accepting payloads on port `8000`.
3. **Celery Asynchronous AI background worker** warming up Hugging Face model weights.
4. **Streamlit analytics dashboard user interface** running cleanly on port `8501`.

To feed real-world data assets straight into the live running container layers, open a separate terminal pane tab, activate your virtual environment space, and launch your ingestion simulation engine faucet:
```bash
source venv/bin/activate
python simulator.py
```
Open your web browser and navigate directly to your live indicator terminal window layout on: 👉 `http://localhost:8501`

## Automated Testing
Run the full test suite:
```bash
pytest test_main.py -v
```

The test suite covers:
- **News Ingestion Endpoint**: Validates REST API correctly processes and queues payloads
- **Input Validation**: Tests for missing/empty parameters, special characters, unicode, and long headlines
- **Database Persistence**: Verifies ORM layer correctly writes and reads from SQLite
- **Results Endpoint**: Confirms data retrieval functionality
- **Data Feed Simulator**: Validates simulator configuration and payload structure
- **Celery Task Mocking**: Ensures async task queue integration works correctly
