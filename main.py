from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
import models
from tasks import process_sentiment_async

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Financial Ticker Engineering Platform")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/news/ingest")
def ingest_news(ticker: str = Query(..., min_length=1), headline: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    new_article = models.NewsArticle(ticker=ticker.upper(), headline=headline)
    db.add(new_article)
    db.commit()
    db.refresh(new_article)
    
    process_sentiment_async.delay(new_article.id)
    return {"status": "queued", "article_id": new_article.id}

@app.get("/news/results")
def get_all_results(db: Session = Depends(get_db)):
    return db.query(models.NewsArticle).all()
