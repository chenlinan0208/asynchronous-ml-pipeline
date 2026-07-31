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

## Live System Initialization Instructions
1. Initialize local broker cache service: `brew services start redis`
2. Spin up Uvicorn ASGI client thread server: `uvicorn main:app --reload`
3. Launch decoupled Celery background worker threads: `celery -A tasks.celery_app worker --loglevel=info --pool=solo`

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
