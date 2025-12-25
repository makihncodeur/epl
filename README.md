#  EPL Stats  
## Système de Gestion et d’Analyse des Performances Scolaires

**EPL Stats** est une application web développée avec **Django** permettant de centraliser, analyser et visualiser les performances académiques des étudiants de l’EPL.  
L’application transforme des fichiers CSV bruts en un tableau de bord interactif offrant des statistiques détaillées sur les étudiants, les filières, les départements et les taux de réussite.

---

##  Fonctionnalités Clés

### 🔹 Importation de données (Bulk Import)
- Importation rapide de fichiers CSV volumineux.
- Insertions groupées (bulk create).
- Transactions atomiques (sécurité des données).
- Validation automatique des champs.

### 🔹 Tableau de Bord Statistique
- Nombre d’étudiants, filières, départements.
- Moyennes générales.
- Visualisations graphiques (boxplots, comparaisons par genre).

### 🔹 Gestion des Étudiants
- Liste complète des étudiants.
- Recherche multi-critères.
- Tri et pagination performants.

### 🔹 Calcul de Performance Académique
- Calcul automatique : **40 % DS + 60 % Partiel**.
- Badges visuels selon la moyenne.
- Mentions académiques automatiques.

### 🔹 Exportation et Rapports
- Export CSV des statistiques.
- Génération de bulletins PDF individuels.
- QR Code intégré pour vérification.

### 🔹 Interface Moderne
- Dashboard professionnel.
- Navigation fluide et responsive.

---

##  Stack Technique

- **Backend** : Django 6.0 
- **Langage** : Python 3.14  
- **Analyse de données** : Pandas, NumPy  
- **Base de données** : SQLite  
- **PDF** : WeasyPrint  
- **Frontend** : HTML5, CSS3, Chart.js  
 

---

##  Installation et Configuration

### 1️⃣ Cloner le projet
```bash
git clone <url-de-ton-depot>
cd epl_stats
```

### 2️⃣ Créer un environnement virtuel
```bash
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4️⃣ Appliquer les migrations
```bash
python manage.py makemigrations stats
python manage.py migrate
```

### 5️⃣ Lancer le serveur
```bash
python manage.py runserver
```

 Accès : http://127.0.0.1:8000/

---

##  Structure du Projet

```
epl_stats/
│
├── core/                   # Configuration principale (settings, urls)
├── stats/                  # Application principale
│   ├── models.py           # Modèles (Etudiant, Note, Matiere, Filiere, etc.)
│   ├── views.py            # Vues et logique métier
│   ├── analytics.py        # Calculs statistiques avancés
│   ├── utils.py            # Import CSV optimisé
│   ├── forms.py            # Formulaires Django
│   └── urls.py             # Routes de l’application
│
├── templates/              # Templates HTML
├── static/                 # Fichiers CSS et images
├── manage.py               # Point d’entrée Django
└── requirements.txt        # Dépendances du projet

---

##  Format du Fichier CSV

Le fichier CSV doit contenir exactement les colonnes suivantes :

Matricule,
Nom_Prenoms,
Genre,
Age,
Date_Naissance,
Departement,
Filiere,
Niveau,
Annee_Academique,
UE,
Matiere,
Enseignant,
Note_DS,
Note_Partielle


⚠️ Respecter la casse et l’orthographe des colonne

##  Optimisations

- Évitement du N+1 Query
- Pagination
- Transactions atomiques
- Calculs optimisés via Pandas

---

##  Important

Avant de rendre le projet :
```bash
pip freeze > requirements.txt
```

---

##  Contexte Académique

Projet réalisé dans le cadre de la gestion et l’analyse des performances scolaires de l’EPL.

---


