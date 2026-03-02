from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.settings import settings


engine = create_engine(settings.POSTGRES_URL)
SessionLocal = sessionmaker[Session](bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as exc:
        db.rollback()
        db.commit()
        raise exc
    finally:
        db.close()
