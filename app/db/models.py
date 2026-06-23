from app.db.database import Base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime





class URLMap(Base):
    __tablename__ = "urls"
    id: int = Column(Integer, primary_key=True, index=True)
    original_url: str = Column(String, nullable=False)
    created_at: datetime = Column(DateTime, nullable=False, default=datetime.utcnow)



class ClickMetric(Base):
    __tablename__ = "click_metrics"
    id = Column(Integer, primary_key=True, index=True)
    url_id = Column(Integer, ForeignKey("urls.id"), nullable=False)
    clicked_at = Column(DateTime, nullable=False, default=datetime.utcnow)



    

