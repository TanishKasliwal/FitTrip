from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "sqlite:///fittrip.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Every database model inherits from this."""
    pass


def get_db():
    """Give each request its own session, then close it."""
    with SessionLocal() as session:
        yield session
