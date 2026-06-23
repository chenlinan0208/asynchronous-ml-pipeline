from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from database import Base

class NewsArticle(Base):
    __tablename__ = "news_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True)
    headline = Column(String)
    sentiment_score = Column(Float, nullable=True) 
    timestamp = Column(DateTime, default=datetime.utcnow)
