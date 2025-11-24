from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import oauth2_scheme, decode_access_token
from app.models import Utilisateur

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Utilisateur:
    """Récupère l'utilisateur actuel à partir du token JWT"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Impossible de valider les identifiants",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    email: str = payload.get("sub")
    user_id: int = payload.get("user_id")
    
    if email is None or user_id is None:
        raise credentials_exception
    
    user = db.query(Utilisateur).filter(Utilisateur.id_utilisateur == user_id).first()
    if user is None:
        raise credentials_exception
    
    if not user.est_actif:
        raise HTTPException(status_code=400, detail="Utilisateur inactif")
    
    return user

async def get_current_active_user(
    current_user: Utilisateur = Depends(get_current_user)
) -> Utilisateur:
    """Vérifie que l'utilisateur est actif"""
    if not current_user.est_actif:
        raise HTTPException(status_code=400, detail="Utilisateur inactif")
    return current_user

def require_role(allowed_roles: list[str]):
    """Décorateur pour restreindre l'accès selon les rôles"""
    async def role_checker(current_user: Utilisateur = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Accès refusé : permissions insuffisantes"
            )
        return current_user
    return role_checker