from sqlalchemy.orm import Session

from api.cache import TTLCacheStore
from config import settings
from db.database import SessionLocal


cache_store = TTLCacheStore(ttl_seconds=settings.api_cache_ttl_seconds)


def get_db() -> Session:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

