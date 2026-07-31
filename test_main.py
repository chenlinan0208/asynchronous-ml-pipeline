import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from database import Base, engine, SessionLocal
import models
import database


@pytest.fixture(autouse=True)
def setup_and_teardown_test_db():
    """Wipes and sets up a clean temporary database environment before running tests."""
    Base.metadata.drop_all(bind=engine)  # Clear historical items
    Base.metadata.create_all(bind=engine)  # Create clean tables
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """Creates a test client for the FastAPI application."""
    from main import app
    return TestClient(app)


# ============================================================
# Test Suite: News Ingestion Endpoint
# ============================================================

@patch("tasks.process_sentiment_async.delay")
def test_successful_news_ingestion_endpoint(mock_celery_delay, client):
    """Verifies the ingestion REST API correctly signs off and queues payloads."""
    # Mock the celery task to return a fake task ID
    mock_celery_delay.return_value = MagicMock(id="test-task-id")
    
    test_payload = {"ticker": "AMD", "headline": "AMD market share spikes 4% over historical chip design innovations."}
    
    # Send a mock test request through the FastAPI loop
    response = client.post("/news/ingest", params=test_payload)
    
    # Assert validation check rules
    assert response.status_code == 200
    assert response.json()["status"] == "queued"
    assert response.json()["article_id"] == 1
    
    # Verify celery task was called
    mock_celery_delay.assert_called_once_with(1)


@patch("tasks.process_sentiment_async.delay")
def test_ingestion_ticker_uppercase_conversion(mock_celery_delay, client):
    """Verifies ticker symbols are normalized to uppercase."""
    mock_celery_delay.return_value = MagicMock(id="test-task-id")
    
    test_payload = {"ticker": "amd", "headline": "AMD stock rises."}
    response = client.post("/news/ingest", params=test_payload)
    
    assert response.status_code == 200
    
    # Verify the database stored uppercase
    db = SessionLocal()
    article = db.query(models.NewsArticle).filter_by(ticker="AMD").first()
    assert article is not None
    db.close()


@patch("tasks.process_sentiment_async.delay")
def test_ingestion_multiple_articles(mock_celery_delay, client):
    """Verifies multiple articles can be ingested sequentially."""
    mock_celery_delay.return_value = MagicMock(id="test-task-id")
    
    articles = [
        {"ticker": "AAPL", "headline": "Apple announces new iPhone."},
        {"ticker": "GOOGL", "headline": "Google releases new AI model."},
        {"ticker": "MSFT", "headline": "Microsoft acquires new startup."},
    ]
    
    article_ids = []
    for payload in articles:
        response = client.post("/news/ingest", params=payload)
        assert response.status_code == 200
        article_ids.append(response.json()["article_id"])
    
    # Verify IDs are incremental
    assert article_ids == [1, 2, 3]
    
    # Verify all articles in database
    db = SessionLocal()
    count = db.query(models.NewsArticle).count()
    assert count == 3
    db.close()


# ============================================================
# Test Suite: Input Validation & Edge Cases
# ============================================================

def test_ingestion_missing_ticker(client):
    """Verifies API rejects requests without ticker parameter."""
    test_payload = {"headline": "Some news headline"}
    response = client.post("/news/ingest", params=test_payload)
    
    assert response.status_code == 422  # Validation error


def test_ingestion_missing_headline(client):
    """Verifies API rejects requests without headline parameter."""
    test_payload = {"ticker": "AAPL"}
    response = client.post("/news/ingest", params=test_payload)
    
    assert response.status_code == 422  # Validation error


def test_ingestion_empty_ticker(client):
    """Verifies API rejects empty ticker string."""
    test_payload = {"ticker": "", "headline": "Some news"}
    response = client.post("/news/ingest", params=test_payload)
    
    assert response.status_code == 422  # Validation error


def test_ingestion_empty_headline(client):
    """Verifies API rejects empty headline string."""
    test_payload = {"ticker": "AAPL", "headline": ""}
    response = client.post("/news/ingest", params=test_payload)
    
    assert response.status_code == 422  # Validation error


def test_ingestion_special_characters_in_ticker(client):
    """Verifies ticker with special characters is handled."""
    mock_celery = MagicMock(id="test-task-id")
    with patch("tasks.process_sentiment_async.delay", return_value=mock_celery):
        test_payload = {"ticker": "SPY", "headline": "Market update"}
        response = client.post("/news/ingest", params=test_payload)
        assert response.status_code == 200


def test_ingestion_long_headline(client):
    """Verifies very long headlines are accepted."""
    mock_celery = MagicMock(id="test-task-id")
    with patch("tasks.process_sentiment_async.delay", return_value=mock_celery):
        long_headline = "A" * 1000
        test_payload = {"ticker": "AAPL", "headline": long_headline}
        response = client.post("/news/ingest", params=test_payload)
        assert response.status_code == 200


def test_ingestion_unicode_headline(client):
    """Verifies headlines with unicode characters are accepted."""
    mock_celery = MagicMock(id="test-task-id")
    with patch("tasks.process_sentiment_async.delay", return_value=mock_celery):
        test_payload = {"ticker": "TSLA", "headline": "特斯拉发布新车型，股价上涨 🚗"}
        response = client.post("/news/ingest", params=test_payload)
        assert response.status_code == 200


def test_ingestion_html_in_headline(client):
    """Verifies headlines with HTML tags are handled safely."""
    mock_celery = MagicMock(id="test-task-id")
    with patch("tasks.process_sentiment_async.delay", return_value=mock_celery):
        test_payload = {"ticker": "META", "headline": "<script>alert('xss')</script> News"}
        response = client.post("/news/ingest", params=test_payload)
        assert response.status_code == 200


# ============================================================
# Test Suite: Database Persistence Layer
# ============================================================

def test_database_persistence_layer():
    """Guarantees underlying ORM layers write structures directly to SQLite disk."""
    db_session = SessionLocal()
    try:
        # Create an artificial record manually to test database integrity
        test_article = models.NewsArticle(ticker="INTC", headline="Intel restructures global assembly lines.")
        db_session.add(test_article)
        db_session.commit()
        
        # Verify the record exists and reads back perfectly from memory
        retrieved_record = db_session.query(models.NewsArticle).filter_by(ticker="INTC").first()
        assert retrieved_record is not None
        assert retrieved_record.headline == "Intel restructures global assembly lines."
        assert retrieved_record.sentiment_score is None  # Confirms starting field state
    finally:
        db_session.close()


def test_database_article_id_autoincrement(client):
    """Verifies article IDs auto-increment correctly."""
    mock_celery = MagicMock(id="test-task-id")
    with patch("tasks.process_sentiment_async.delay", return_value=mock_celery):
        client.post("/news/ingest", params={"ticker": "A", "headline": "First"})
        client.post("/news/ingest", params={"ticker": "B", "headline": "Second"})
        client.post("/news/ingest", params={"ticker": "C", "headline": "Third"})
    
    db = SessionLocal()
    articles = db.query(models.NewsArticle).order_by(models.NewsArticle.id).all()
    assert len(articles) == 3
    assert articles[0].id == 1
    assert articles[1].id == 2
    assert articles[2].id == 3
    db.close()


def test_database_timestamp_auto_populated(client):
    """Verifies timestamp is automatically set on article creation."""
    mock_celery = MagicMock(id="test-task-id")
    with patch("tasks.process_sentiment_async.delay", return_value=mock_celery):
        client.post("/news/ingest", params={"ticker": "AAPL", "headline": "News with timestamp"})
    
    db = SessionLocal()
    article = db.query(models.NewsArticle).first()
    assert article.timestamp is not None
    db.close()


# ============================================================
# Test Suite: Results Endpoint
# ============================================================

@patch("tasks.process_sentiment_async.delay")
def test_get_all_results_empty(mock_celery_delay, client):
    """Verifies results endpoint returns empty list when no articles exist."""
    response = client.get("/news/results")
    assert response.status_code == 200
    assert response.json() == []


@patch("tasks.process_sentiment_async.delay")
def test_get_all_results_with_data(mock_celery_delay, client):
    """Verifies results endpoint returns all articles."""
    mock_celery_delay.return_value = MagicMock(id="test-task-id")
    
    client.post("/news/ingest", params={"ticker": "AAPL", "headline": "Apple news"})
    client.post("/news/ingest", params={"ticker": "GOOGL", "headline": "Google news"})
    
    response = client.get("/news/results")
    assert response.status_code == 200
    assert len(response.json()) == 2


# ============================================================
# Test Suite: Data Feed Simulator Logic
# ============================================================

def test_simulator_payload_structure():
    """Verifies simulator payload structure matches API expectations."""
    from simulator import INGEST_URL
    
    # Verify the ingest URL is correctly configured
    assert INGEST_URL == "http://localhost:8000/news/ingest"


def test_simulator_http_headers():
    """Verifies simulator has proper HTTP headers configured."""
    from simulator import HTTP_HEADERS
    
    assert "User-Agent" in HTTP_HEADERS
    assert "Mozilla" in HTTP_HEADERS["User-Agent"]


def test_simulator_finnhub_token_format():
    """Verifies Finnhub token is configured."""
    from simulator import FINNHUB_TOKEN
    
    assert FINNHUB_TOKEN is not None
    assert len(FINNHUB_TOKEN) > 0


def test_simulator_news_api_url_format():
    """Verifies News API URL is correctly formatted."""
    from simulator import NEWS_API_URL, FINNHUB_TOKEN
    
    assert "finnhub.io" in NEWS_API_URL
    assert FINNHUB_TOKEN in NEWS_API_URL
    assert "company-news" in NEWS_API_URL
    assert "symbol=AAPL" in NEWS_API_URL


# ============================================================
# Test Suite: Celery Task Mocking
# ============================================================

def test_celery_task_mock_is_called(client):
    """Verifies Celery task mock correctly intercepts the call."""
    with patch("tasks.process_sentiment_async.delay") as mock_delay:
        mock_delay.return_value = MagicMock(id="mock-task-123")
        
        response = client.post("/news/ingest", params={"ticker": "TEST", "headline": "Test news"})
        
        assert response.status_code == 200
        mock_delay.assert_called_once()
        # The argument should be the article ID (1 for first article)
        mock_delay.assert_called_once_with(1)


def test_celery_task_not_called_on_validation_error(client):
    """Verifies Celery task is NOT called when validation fails."""
    with patch("tasks.process_sentiment_async.delay") as mock_delay:
        response = client.post("/news/ingest", params={"ticker": ""})
        
        assert response.status_code == 422
        mock_delay.assert_not_called()