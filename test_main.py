import pytest
from fastapi.testclient import TestClient
from main import app, get_db
from database import Base, engine, SessionLocal
import models

# Set up an isolated clean test client wrapper around our live FastAPI application
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown_test_db():
    """Wipes and sets up a clean temporary database environment before running tests."""
    Base.metadata.drop_all(bind=engine) # Clear historical items
    Base.metadata.create_all(bind=engine) # Create clean tables
    yield
    Base.metadata.drop_all(bind=engine)

def test_successful_news_ingestion_endpoint():
    """Verifies the ingestion REST API correctly signs off and queues payloads."""
    test_payload = {"ticker": "AMD", "headline": "AMD market share spikes 4% over historical chip design innovations."}
    
    # Send a mock test request through the FastAPI loop
    response = client.post("/news/ingest", params=test_payload)
    
    # Assert validation check rules
    assert response.status_code == 200
    assert response.json()["status"] == "queued"
    assert response.json()["article_id"] == 1

def test_database_persistence_layer():
    """Guarantees underlying ORM layers write structures directly to SQLite disk."""
    db_session = SessionLocal()
    try:
        # Create an artifical record manually to test database integrity
        test_article = models.NewsArticle(ticker="INTC", headline="Intel restructures global assembly lines.")
        db_session.add(test_article)
        db_session.commit()
        
        # Verify the record exists and reads back perfectly from memory
        retrieved_record = db_session.query(models.NewsArticle).filter_by(ticker="INTC").first()
        assert retrieved_record is not None
        assert retrieved_record.headline == "Intel restructures global assembly lines."
        assert retrieved_record.sentiment_score is None # Confirms starting field state
    finally:
        db_session.close()
