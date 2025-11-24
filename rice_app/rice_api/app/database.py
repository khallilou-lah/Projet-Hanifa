from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import urllib.parse
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration de la chaîne de connexion
DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_NAME = os.getenv("DB_NAME", "RiziculDB")
DB_DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
DB_TRUSTED_CONNECTION = os.getenv("DB_TRUSTED_CONNECTION", "yes")

# Construction de la chaîne de connexion
params = urllib.parse.quote_plus(
    f"DRIVER={{{DB_DRIVER}}};"
    f"SERVER={DB_SERVER};"
    f"DATABASE={DB_NAME};"
    f"Trusted_Connection={DB_TRUSTED_CONNECTION};"
)

DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={params}"

# Création du moteur SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # Désactive le pooling pour SQL Server avec Windows Auth
    echo=True if os.getenv("DEBUG") == "True" else False,
    future=True
)

# Session locale
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()

# Fonction pour obtenir une session DB
def get_db():
    """
    Dépendance qui fournit une session de base de données.
    À utiliser avec Depends() dans FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Test de connexion
def test_connection():
    """Teste la connexion à la base de données"""
    try:
        with engine.connect() as connection:
            result = connection.execute("SELECT 1")
            print("✅ Connexion à la base de données réussie!")
            return True
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False