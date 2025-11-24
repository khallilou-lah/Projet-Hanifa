from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

# --- Schémas Utilisateur ---
class UtilisateurBase(BaseModel):
    email: EmailStr
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    telephone: Optional[str] = None
    role: str = Field(..., pattern="^(Producteur|Technicien|Acheteur)$")

class UtilisateurCreate(UtilisateurBase):
    mot_de_passe: str = Field(..., min_length=8)

class UtilisateurUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    telephone: Optional[str] = None
    photo_profil: Optional[str] = None

class UtilisateurInDB(UtilisateurBase):
    id_utilisateur: int
    est_actif: bool
    date_creation: datetime
    date_derniere_connexion: Optional[datetime]
    photo_profil: Optional[str]
    
    model_config = ConfigDict(from_attributes=True)

class UtilisateurResponse(UtilisateurInDB):
    """Réponse publique (sans mot de passe)"""
    pass

# --- Schémas Authentification ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    mot_de_passe: str

# --- Schémas Parcelle ---
class ParcelleBase(BaseModel):
    nom_parcelle: str = Field(..., min_length=2, max_length=100)
    superficie: Decimal = Field(..., gt=0)
    adresse: Optional[str] = None
    type_sol: Optional[str] = None
    source_irrigation: Optional[str] = None
    statut: Optional[str] = "Active"

class ParcelleCreate(ParcelleBase):
    coordonnees_wkt: Optional[str] = None  # Format Well-Known Text pour la géométrie

class ParcelleUpdate(BaseModel):
    nom_parcelle: Optional[str] = None
    superficie: Optional[Decimal] = None
    adresse: Optional[str] = None
    type_sol: Optional[str] = None
    source_irrigation: Optional[str] = None
    statut: Optional[str] = None
    coordonnees_wkt: Optional[str] = None

class ParcelleResponse(ParcelleBase):
    id_parcelle: int
    id_proprietaire: int
    date_creation: datetime
    date_derniere_modification: datetime
    coordonnees_wkt: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

# --- Schémas Culture ---
class CultureBase(BaseModel):
    variete_riz: str
    date_semis: date
    date_recolte_prevue: Optional[date] = None
    rendement_prevu: Optional[Decimal] = None
    notes: Optional[str] = None

class CultureCreate(CultureBase):
    id_parcelle: int

class CultureResponse(CultureBase):
    id_culture: int
    id_parcelle: int
    statut_culture: str
    date_creation: datetime
    rendement_reel: Optional[Decimal] = None
    date_recolte_reelle: Optional[date] = None
    
    model_config = ConfigDict(from_attributes=True)

# --- Schémas Conseil Agronomique ---
class ConseilResponse(BaseModel):
    id_conseil: int
    type_conseil: str
    titre: str
    contenu: str
    priorite: str
    date_generation: datetime
    est_lu: bool
    
    model_config = ConfigDict(from_attributes=True)
