from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base, test_connection
from app.routers import auth, utilisateurs, parcelles
import os

# Création des tables (si nécessaire)
# Base.metadata.create_all(bind=engine)

# Initialisation de FastAPI
app = FastAPI(
    title="RiziculDB API",
    description="API pour l'application web progressive de la filière rizicole",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentification"])
app.include_router(utilisateurs.router, prefix="/api/utilisateurs", tags=["Utilisateurs"])
app.include_router(parcelles.router, prefix="/api/parcelles", tags=["Parcelles"])

@app.on_event("startup")
async def startup_event():
    """Événement au démarrage de l'application"""
    print("🚀 Démarrage de l'API RiziculDB...")
    test_connection()

@app.get("/")
async def root():
    """Route racine"""
    return {
        "message": "Bienvenue sur l'API RiziculDB",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Vérification de l'état de l'API"""
    return {
        "status": "healthy",
        "database": "connected"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )