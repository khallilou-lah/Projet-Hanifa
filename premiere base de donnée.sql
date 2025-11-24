-- =====================================================
-- Script de création de la base de données RiziculDB
-- Application Web Progressive pour la filière rizicole
-- =====================================================

-- Création de la base de données
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'RiziculDB')
BEGIN
    CREATE DATABASE RiziculDB;
END
GO

USE RiziculDB;
GO

-- =====================================================
-- TABLE: Utilisateurs
-- Gestion des utilisateurs avec leurs rôles
-- =====================================================
CREATE TABLE Utilisateurs (
    id_utilisateur INT PRIMARY KEY IDENTITY(1,1),
    nom NVARCHAR(100) NOT NULL,
    prenom NVARCHAR(100) NOT NULL,
    email NVARCHAR(255) UNIQUE NOT NULL,
    telephone NVARCHAR(20),
    mot_de_passe_hash NVARCHAR(255) NOT NULL,
    role NVARCHAR(20) CHECK (role IN ('Producteur', 'Technicien', 'Acheteur')) NOT NULL,
    est_actif BIT DEFAULT 1,
    date_creation DATETIME DEFAULT GETDATE(),
    date_derniere_connexion DATETIME,
    photo_profil NVARCHAR(500),
    CONSTRAINT CK_Email_Format CHECK (email LIKE '%@%')
);
GO

-- Index pour optimiser les recherches par email
CREATE INDEX IX_Utilisateurs_Email ON Utilisateurs(email);
CREATE INDEX IX_Utilisateurs_Role ON Utilisateurs(role);
GO

-- =====================================================
-- TABLE: Parcelles
-- Gestion des parcelles agricoles avec données géospatiales
-- =====================================================
CREATE TABLE Parcelles (
    id_parcelle INT PRIMARY KEY IDENTITY(1,1),
    id_proprietaire INT NOT NULL,
    nom_parcelle NVARCHAR(100) NOT NULL,
    superficie DECIMAL(10, 2) NOT NULL, -- en hectares
    coordonnees GEOGRAPHY, -- Type géospatial SQL Server
    adresse NVARCHAR(500),
    type_sol NVARCHAR(50),
    source_irrigation NVARCHAR(100),
    date_creation DATETIME DEFAULT GETDATE(),
    date_derniere_modification DATETIME DEFAULT GETDATE(),
    statut NVARCHAR(20) CHECK (statut IN ('Active', 'Inactive', 'En jachère')) DEFAULT 'Active',
    CONSTRAINT FK_Parcelles_Utilisateurs FOREIGN KEY (id_proprietaire) 
        REFERENCES Utilisateurs(id_utilisateur) ON DELETE CASCADE
);
GO

-- Index spatiaux pour optimiser les requêtes géographiques
CREATE SPATIAL INDEX IX_Parcelles_Coordonnees ON Parcelles(coordonnees)
    USING GEOGRAPHY_GRID
    WITH (GRIDS = (LEVEL_1 = MEDIUM, LEVEL_2 = MEDIUM, LEVEL_3 = MEDIUM, LEVEL_4 = MEDIUM));

CREATE INDEX IX_Parcelles_Proprietaire ON Parcelles(id_proprietaire);
GO

-- =====================================================
-- TABLE: Cultures
-- Suivi des cycles de culture sur les parcelles
-- =====================================================
CREATE TABLE Cultures (
    id_culture INT PRIMARY KEY IDENTITY(1,1),
    id_parcelle INT NOT NULL,
    variete_riz NVARCHAR(100) NOT NULL,
    date_semis DATE NOT NULL,
    date_recolte_prevue DATE,
    date_recolte_reelle DATE,
    rendement_prevu DECIMAL(10, 2), -- en tonnes/ha
    rendement_reel DECIMAL(10, 2),
    statut_culture NVARCHAR(30) CHECK (statut_culture IN ('En préparation', 'Semis', 'Croissance', 'Floraison', 'Maturation', 'Récolté')) DEFAULT 'En préparation',
    notes TEXT,
    date_creation DATETIME DEFAULT GETDATE(),
    CONSTRAINT FK_Cultures_Parcelles FOREIGN KEY (id_parcelle) 
        REFERENCES Parcelles(id_parcelle) ON DELETE CASCADE
);
GO

CREATE INDEX IX_Cultures_Parcelle ON Cultures(id_parcelle);
CREATE INDEX IX_Cultures_Statut ON Cultures(statut_culture);
GO

-- =====================================================
-- TABLE: Observations_Terrain
-- Collecte de données terrain (peut être synchronisée depuis MongoDB)
-- =====================================================
CREATE TABLE Observations_Terrain (
    id_observation INT PRIMARY KEY IDENTITY(1,1),
    id_culture INT NOT NULL,
    id_observateur INT NOT NULL,
    type_observation NVARCHAR(50) CHECK (type_observation IN ('Santé des plants', 'Maladies', 'Ravageurs', 'Irrigation', 'Fertilisation', 'Météo', 'Autre')) NOT NULL,
    description TEXT,
    photo_url NVARCHAR(500),
    coordonnees_gps GEOGRAPHY,
    date_observation DATETIME DEFAULT GETDATE(),
    est_synchronise BIT DEFAULT 0, -- Pour tracking de la sync depuis l'app hors ligne
    donnees_brutes_json NVARCHAR(MAX), -- Stockage JSON pour flexibilité
    CONSTRAINT FK_Observations_Cultures FOREIGN KEY (id_culture) 
        REFERENCES Cultures(id_culture) ON DELETE CASCADE,
    CONSTRAINT FK_Observations_Utilisateurs FOREIGN KEY (id_observateur) 
        REFERENCES Utilisateurs(id_utilisateur)
);
GO

CREATE INDEX IX_Observations_Culture ON Observations_Terrain(id_culture);
CREATE INDEX IX_Observations_Date ON Observations_Terrain(date_observation);
GO

-- =====================================================
-- TABLE: Conseils_Agronomiques
-- Stockage des conseils générés par le système
-- =====================================================
CREATE TABLE Conseils_Agronomiques (
    id_conseil INT PRIMARY KEY IDENTITY(1,1),
    id_parcelle INT NOT NULL,
    id_culture INT,
    type_conseil NVARCHAR(50) CHECK (type_conseil IN ('Irrigation', 'Fertilisation', 'Traitement', 'Récolte', 'Général')) NOT NULL,
    titre NVARCHAR(200) NOT NULL,
    contenu TEXT NOT NULL,
    priorite NVARCHAR(20) CHECK (priorite IN ('Basse', 'Moyenne', 'Haute', 'Urgente')) DEFAULT 'Moyenne',
    date_generation DATETIME DEFAULT GETDATE(),
    date_validite DATE,
    est_lu BIT DEFAULT 0,
    est_applique BIT DEFAULT 0,
    score_pertinence DECIMAL(3, 2), -- Score de 0 à 1 généré par l'IA
    CONSTRAINT FK_Conseils_Parcelles FOREIGN KEY (id_parcelle) 
        REFERENCES Parcelles(id_parcelle) ON DELETE CASCADE,
    CONSTRAINT FK_Conseils_Cultures FOREIGN KEY (id_culture) 
        REFERENCES Cultures(id_culture)
);
GO

CREATE INDEX IX_Conseils_Parcelle ON Conseils_Agronomiques(id_parcelle);
CREATE INDEX IX_Conseils_Priorite ON Conseils_Agronomiques(priorite);
CREATE INDEX IX_Conseils_Date ON Conseils_Agronomiques(date_generation);
GO

-- =====================================================
-- TABLE: Intrants
-- Gestion des intrants agricoles (engrais, pesticides, etc.)
-- =====================================================
CREATE TABLE Intrants (
    id_intrant INT PRIMARY KEY IDENTITY(1,1),
    id_culture INT NOT NULL,
    type_intrant NVARCHAR(50) CHECK (type_intrant IN ('Engrais', 'Pesticide', 'Herbicide', 'Semences', 'Autre')) NOT NULL,
    nom_produit NVARCHAR(150) NOT NULL,
    quantite DECIMAL(10, 2) NOT NULL,
    unite NVARCHAR(20) NOT NULL, -- kg, L, sacs, etc.
    cout DECIMAL(12, 2),
    date_application DATE NOT NULL,
    applique_par INT,
    notes TEXT,
    CONSTRAINT FK_Intrants_Cultures FOREIGN KEY (id_culture) 
        REFERENCES Cultures(id_culture) ON DELETE CASCADE,
    CONSTRAINT FK_Intrants_Utilisateurs FOREIGN KEY (applique_par) 
        REFERENCES Utilisateurs(id_utilisateur)
);
GO

CREATE INDEX IX_Intrants_Culture ON Intrants(id_culture);
GO

-- =====================================================
-- TABLE: Transactions
-- Gestion des transactions commerciales
-- =====================================================
CREATE TABLE Transactions (
    id_transaction INT PRIMARY KEY IDENTITY(1,1),
    id_vendeur INT NOT NULL,
    id_acheteur INT NOT NULL,
    id_culture INT NOT NULL,
    quantite DECIMAL(10, 2) NOT NULL, -- en tonnes
    prix_unitaire DECIMAL(10, 2) NOT NULL, -- par tonne
    montant_total AS (quantite * prix_unitaire) PERSISTED,
    statut_transaction NVARCHAR(30) CHECK (statut_transaction IN ('En négociation', 'Confirmée', 'En livraison', 'Livrée', 'Annulée')) DEFAULT 'En négociation',
    date_transaction DATETIME DEFAULT GETDATE(),
    date_livraison_prevue DATE,
    date_livraison_reelle DATE,
    mode_paiement NVARCHAR(50),
    notes TEXT,
    CONSTRAINT FK_Transactions_Vendeur FOREIGN KEY (id_vendeur) 
        REFERENCES Utilisateurs(id_utilisateur),
    CONSTRAINT FK_Transactions_Acheteur FOREIGN KEY (id_acheteur) 
        REFERENCES Utilisateurs(id_utilisateur),
    CONSTRAINT FK_Transactions_Culture FOREIGN KEY (id_culture) 
        REFERENCES Cultures(id_culture)
);
GO

CREATE INDEX IX_Transactions_Vendeur ON Transactions(id_vendeur);
CREATE INDEX IX_Transactions_Acheteur ON Transactions(id_acheteur);
CREATE INDEX IX_Transactions_Statut ON Transactions(statut_transaction);
GO

-- =====================================================
-- TABLE: Sessions_Chatbot
-- Gestion des conversations avec l'assistant intelligent
-- =====================================================
CREATE TABLE Sessions_Chatbot (
    id_session INT PRIMARY KEY IDENTITY(1,1),
    id_utilisateur INT NOT NULL,
    date_debut DATETIME DEFAULT GETDATE(),
    date_fin DATETIME,
    contexte_json NVARCHAR(MAX), -- Stockage du contexte de conversation
    nombre_messages INT DEFAULT 0,
    CONSTRAINT FK_Sessions_Utilisateurs FOREIGN KEY (id_utilisateur) 
        REFERENCES Utilisateurs(id_utilisateur) ON DELETE CASCADE
);
GO

CREATE TABLE Messages_Chatbot (
    id_message INT PRIMARY KEY IDENTITY(1,1),
    id_session INT NOT NULL,
    role NVARCHAR(20) CHECK (role IN ('user', 'assistant')) NOT NULL,
    contenu TEXT NOT NULL,
    date_message DATETIME DEFAULT GETDATE(),
    CONSTRAINT FK_Messages_Sessions FOREIGN KEY (id_session) 
        REFERENCES Sessions_Chatbot(id_session) ON DELETE CASCADE
);
GO

CREATE INDEX IX_Messages_Session ON Messages_Chatbot(id_session);
GO

-- =====================================================
-- DONNÉES DE TEST (Optionnel)
-- =====================================================

-- Insertion d'utilisateurs de test
INSERT INTO Utilisateurs (nom, prenom, email, telephone, mot_de_passe_hash, role) VALUES
('Kamga', 'Jean', 'jean.kamga@rizicole.cm', '+237690123456', '$2b$12$example_hash_1', 'Producteur'),
('Nkotto', 'Marie', 'marie.nkotto@rizicole.cm', '+237691234567', '$2b$12$example_hash_2', 'Technicien'),
('Fouda', 'Paul', 'paul.fouda@rizicole.cm', '+237692345678', '$2b$12$example_hash_3', 'Acheteur');
GO

-- Message de confirmation
PRINT '✅ Base de données RiziculDB créée avec succès!';
PRINT '📊 Tables créées: 11 tables principales';
PRINT '🔑 Index et contraintes: Configurés';
PRINT '👥 Utilisateurs de test: 3 insérés';
GO