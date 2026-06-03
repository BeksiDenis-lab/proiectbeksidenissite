from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# ─────────────────────────────────────────────────────────────
# Configurare conexiune MySQL
# Setează variabila de mediu DATABASE_URL sau modifică direct:
# "mysql+pymysql://user:password@localhost:3306/shopdb"
# ─────────────────────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:@localhost/proiect")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,       # verifică conexiunea înainte de utilizare
    pool_recycle=300,          # reconectare la fiecare 5 minute
    echo=False                 # pune True pentru a vedea query-urile SQL
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependency injection pentru sesiunea DB (folosit în rute)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
