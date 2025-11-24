from sqlalchemy import Column, Integer, String, DateTime, Decimal, Boolean, Text, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
from app.database import Base

class Utilisateur(Base):
    __tablename__ = "Utilisateurs"
    
    id_utilisateur = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    telephone = Column(String(20))
    mot_de_passe_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, index=True)
    est_actif = Column(Boolean, default=True)
    date_creation = Column(DateTime, default=func.getdate())
    date_derniere_connexion = Column(DateTime)
    photo_profil = Column(String(500))
    
    # Relations
    parcelles = relationship("Parcelle", back_populates="proprietaire", cascade="all, delete-orphan")
    observations = relationship("ObservationTerrain", back_populates="observateur")
    
    __table_args__ = (
        CheckConstraint("role IN ('Producteur', 'Technicien', 'Acheteur')", name='CK_Role'),
    )

class Parcelle(Base):
    __tablename__ = "Parcelles"
    
    id_parcelle = Column(Integer, primary_key=True, index=True)
    id_proprietaire = Column(Integer, ForeignKey("Utilisateurs.id_utilisateur", ondelete="CASCADE"), nullable=False)
    nom_parcelle = Column(String(100), nullable=False)
    superficie = Column(Decimal(10, 2), nullable=False)
    coordonnees = Column(Geography(geometry_type='POLYGON', srid=4326))
    adresse = Column(String(500))
    type_sol = Column(String(50))
    source_irrigation = Column(String(100))
    date_creation = Column(DateTime, default=func.getdate())
    date_derniere_modification = Column(DateTime, default=func.getdate(), onupdate=func.getdate())
    statut = Column(String(20), default='Active')
    
    # Relations
    proprietaire = relationship("Utilisateur", back_populates="parcelles")
    cultures = relationship("Culture", back_populates="parcelle", cascade="all, delete-orphan")
    conseils = relationship("ConseilAgronomique", back_populates="parcelle", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("statut IN ('Active', 'Inactive', 'En jachère')", name='CK_Statut_Parcelle'),
    )

class Culture(Base):
    __tablename__ = "Cultures"
    
    id_culture = Column(Integer, primary_key=True, index=True)
    id_parcelle = Column(Integer, ForeignKey("Parcelles.id_parcelle", ondelete="CASCADE"), nullable=False)
    variete_riz = Column(String(100), nullable=False)
    date_semis = Column(Date, nullable=False)
    date_recolte_prevue = Column(Date)
    date_recolte_reelle = Column(Date)
    rendement_prevu = Column(Decimal(10, 2))
    rendement_reel = Column(Decimal(10, 2))
    statut_culture = Column(String(30), default='En préparation')
    notes = Column(Text)
    date_creation = Column(DateTime, default=func.getdate())
    
    # Relations
    parcelle = relationship("Parcelle", back_populates="cultures")
    observations = relationship("ObservationTerrain", back_populates="culture", cascade="all, delete-orphan")
    intrants = relationship("Intrant", back_populates="culture", cascade="all, delete-orphan")

class ObservationTerrain(Base):
    __tablename__ = "Observations_Terrain"
    
    id_observation = Column(Integer, primary_key=True, index=True)
    id_culture = Column(Integer, ForeignKey("Cultures.id_culture", ondelete="CASCADE"), nullable=False)
    id_observateur = Column(Integer, ForeignKey("Utilisateurs.id_utilisateur"), nullable=False)
    type_observation = Column(String(50), nullable=False)
    description = Column(Text)
    photo_url = Column(String(500))
    coordonnees_gps = Column(Geography(geometry_type='POINT', srid=4326))
    date_observation = Column(DateTime, default=func.getdate())
    est_synchronise = Column(Boolean, default=False)
    donnees_brutes_json = Column(Text)
    
    # Relations
    culture = relationship("Culture", back_populates="observations")
    observateur = relationship("Utilisateur", back_populates="observations")

class ConseilAgronomique(Base):
    __tablename__ = "Conseils_Agronomiques"
    
    id_conseil = Column(Integer, primary_key=True, index=True)
    id_parcelle = Column(Integer, ForeignKey("Parcelles.id_parcelle", ondelete="CASCADE"), nullable=False)
    id_culture = Column(Integer, ForeignKey("Cultures.id_culture"))
    type_conseil = Column(String(50), nullable=False)
    titre = Column(String(200), nullable=False)
    contenu = Column(Text, nullable=False)
    priorite = Column(String(20), default='Moyenne')
    date_generation = Column(DateTime, default=func.getdate())
    date_validite = Column(Date)
    est_lu = Column(Boolean, default=False)
    est_applique = Column(Boolean, default=False)
    score_pertinence = Column(Decimal(3, 2))
    
    # Relations
    parcelle = relationship("Parcelle", back_populates="conseils")

class Intrant(Base):
    __tablename__ = "Intrants"
    
    id_intrant = Column(Integer, primary_key=True, index=True)
    id_culture = Column(Integer, ForeignKey("Cultures.id_culture", ondelete="CASCADE"), nullable=False)
    type_intrant = Column(String(50), nullable=False)
    nom_produit = Column(String(150), nullable=False)
    quantite = Column(Decimal(10, 2), nullable=False)
    unite = Column(String(20), nullable=False)
    cout = Column(Decimal(12, 2))
    date_application = Column(Date, nullable=False)
    applique_par = Column(Integer, ForeignKey("Utilisateurs.id_utilisateur"))
    notes = Column(Text)
    
    # Relations
    culture = relationship("Culture", back_populates="intrants")
