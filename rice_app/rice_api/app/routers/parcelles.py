from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from geoalchemy2.shape import to_shape, from_shape
from shapely import wkt
from shapely.geometry import shape
from app.database import get_db
from app.models import Parcelle, Utilisateur
from app.schemas import ParcelleCreate, ParcelleResponse, ParcelleUpdate
from app.dependencies import get_current_user, require_role

router = APIRouter()

@router.post("/", response_model=ParcelleResponse, status_code=status.HTTP_201_CREATED)
async def create_parcelle(
    parcelle: ParcelleCreate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_role(["Producteur", "Technicien"]))
):
    """Crée une nouvelle parcelle"""
    new_parcelle = Parcelle(
        id_proprietaire=current_user.id_utilisateur,
        nom_parcelle=parcelle.nom_parcelle,
        superficie=parcelle.superficie,
        adresse=parcelle.adresse,
        type_sol=parcelle.type_sol,
        source_irrigation=parcelle.source_irrigation,
        statut=parcelle.statut
    )
    
    # Traiter les coordonnées géographiques si fournies
    if parcelle.coordonnees_wkt:
        try:
            geom = wkt.loads(parcelle.coordonnees_wkt)
            new_parcelle.coordonnees = from_shape(geom, srid=4326)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Format de coordonnées invalide: {str(e)}")
    
    db.add(new_parcelle)
    db.commit()
    db.refresh(new_parcelle)
    
    return new_parcelle

@router.get("/", response_model=List[ParcelleResponse])
async def list_parcelles(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    """Liste les parcelles de l'utilisateur connecté"""
    parcelles = db.query(Parcelle).filter(
        Parcelle.id_proprietaire == current_user.id_utilisateur
    ).offset(skip).limit(limit).all()
    
    return parcelles

@router.get("/{parcelle_id}", response_model=ParcelleResponse)
async def get_parcelle(
    parcelle_id: int,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    """Récupère une parcelle par son ID"""
    parcelle = db.query(Parcelle).filter(Parcelle.id_parcelle == parcelle_id).first()
    
    if not parcelle:
        raise HTTPException(status_code=404, detail="Parcelle non trouvée")
    
    # Vérifier que l'utilisateur a accès à cette parcelle
    if parcelle.id_proprietaire != current_user.id_utilisateur and current_user.role != "Technicien":
        raise HTTPException(status_code=403, detail="Accès refusé")
    
    return parcelle