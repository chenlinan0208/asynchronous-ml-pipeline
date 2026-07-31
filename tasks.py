import os
from celery import Celery
from transformers import pipeline
from database import SessionLocal
from models import NewsArticle


REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0") 
celery_app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)


print("Loading NLP Sentiment Model...")
nlp_model = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

@celery_app.task
def process_sentiment_async(article_id: int):
    db = SessionLocal()
    try:
        article = db.query(NewsArticle).filter(NewsArticle.id == article_id).first()
        if article:
            result = nlp_model(article.headline)[0]
            score = result["score"]
            if result["label"] == "NEGATIVE":
                score = -score
                
            article.sentiment_score = score
            db.commit()
            print(f"Success: Processed {article.ticker} | Score: {score}")
    finally:
        db.close()
