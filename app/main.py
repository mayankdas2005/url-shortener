from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.db.database import engine, Base, SessionLocal
from app.db.models import URLMap, ClickMetric
from app.db.schemas import URLCreate, URLResponse
from app.core.encoder import encode, decode
from app.cache import redis_client



app = FastAPI()
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def log_click(url_id: int):
    """Background task to log a click event in the database."""
    db = SessionLocal()
    try:
        metric = ClickMetric(url_id=url_id)
        db.add(metric)
        db.commit()
    except Exception as e:
        # Avoid crashing background worker threads
        print(f"Error logging click metric: {e}")
    finally:
        db.close()


@app.get("/", tags = ["Read"])
async def read():
    return {"message" : "Welcome to the URL Shortener API"}


@app.post("/v1/shorten", status_code=status.HTTP_201_CREATED, tags = ["Create"])
async def shorten(payload: URLCreate, db: Session = Depends(get_db)):
    longurl = URLMap(original_url = str(payload.original_url))
    db.add(longurl)
    db.commit()
    db.refresh(longurl)

    short_code = encode(longurl.id)
    
    # Proactively cache the short code -> long URL mapping in Redis (24-hour TTL)
    try:
        redis_client.setex(short_code, 86400, str(payload.original_url))
    except Exception as e:
        print(f"Redis write error: {e}")

    short_url = f"http://localhost:8000/{short_code}"
    return URLResponse(short_url = short_url)


@app.get("/{short_code}")
async def redirect_long_url(short_code: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # 1. Cache-Aside Check: Check Redis first
    try:
        cached_url = redis_client.get(short_code)
    except Exception as e:
        print(f"Redis read error: {e}")
        cached_url = None

    if cached_url:
        # Cache Hit! Run log_click asynchronously and redirect immediately.
        try:
            code_id = decode(short_code)
            background_tasks.add_task(log_click, code_id)
        except Exception as e:
            print(f"Decode error on cache hit: {e}")
        return RedirectResponse(cached_url, status_code=status.HTTP_302_FOUND)

    # 2. Cache Miss: Fall back to SQLite database
    try:
        code_id = decode(short_code)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    result = db.query(URLMap).filter(URLMap.id == code_id).first()
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    # Write to Redis to prevent future cache misses (24-hour TTL)
    try:
        redis_client.setex(short_code, 86400, result.original_url)
    except Exception as e:
        print(f"Redis write error: {e}")

    # Run click logging asynchronously
    background_tasks.add_task(log_click, result.id)

    return RedirectResponse(result.original_url, status_code=status.HTTP_302_FOUND)




