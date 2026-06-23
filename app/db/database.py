from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase




engine = create_engine("sqlite:///url_shortner.db", connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass



