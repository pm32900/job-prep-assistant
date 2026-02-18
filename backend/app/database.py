from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.exc import OperationalError

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping = True,
    pool_size = 5,
    max_overflow = 10,
    echo = settings.DEBUG,
)


SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush = False,
)

class Base(DeclarativeBase):
    pass

def get_db():
    """
    FastAPI dependency that provides a database session per request.
    Guarantees the session is closed after the request, even on errors.
    """

    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        raise
    finally:
        db.close()

def verify_database_connection() -> bool:
    """
    Test database connectivity. Called at startup to fail fast if the database is not available.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection verified successfully.")
        return True
    except OperationalError as e:
        logger.error("Failed to connect to the database: %s", str(e))
        return False
    