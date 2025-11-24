from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Utilisateur
from app.schemas import UtilisateurResponse, UtilisateurUpdate
from app.dependencies import get_current_user, require_role

router = APIRouter()

@router.get("/me", response_model=UtilisateurResponse)
async def get_current_user_info(current_user: Utilisateur = Depends(get_current_user)):
    """Récupère les informations de l'utilisateur connecté"""
    return current_user

@router.get("/", response_model=List[UtilisateurResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_role(["Technicien"]))
):
    """Liste tous les utilisateurs (réservé aux techniciens)"""
    users = db.query(Utilisateur).offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UtilisateurResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    """Récupère un utilisateur par son ID"""
    user = db.query(Utilisateur).filter(Utilisateur.id_utilisateur == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    return user

@router.put("/me", response_model=UtilisateurResponse)
async def update_current_user(
    user_update: UtilisateurUpdate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user)
):
    """Met à jour les informations de l'utilisateur connecté"""
    for key, value in user_update.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)
    
    db.commit()
    db.refresh(current_user)
    return current_user