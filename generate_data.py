import pandas as pd
import numpy as np
import random
from faker import Faker

fake = Faker('fr_FR')

# ======================================================
# 1. STRUCTURE DE L'ÉCOLE
# ======================================================

STRUCTURE_EPL = {
    'Informatique': ['IS', 'IA Big Data', 'SCOM'],
    'Génie Civil': ['GCI', 'GCB'],
    'Énergies Renouvelables': ['ERI', 'ERE'],
}

MATIERES_PAR_FILIERE = {
    'IS': [
        'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
    'IA Big Data': [
         'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
    'SCOM': [
         'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
    'GCI': [
         'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
    'GCB': [
         'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
    'ERI': [
         'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
    'ERE': [
         'Practical English', 'Droit, Ethique et Propriété Intellectuelle',
        'Business Intelligence et entrepôt de données', 'Conception et Programmation', 
        'Management de projets','Fondements Théoriques de l’Informatique','Systèmes d’aide à la décision','Programmation avancée 1: python pour la data science',
        'Création et Gestion d’entreprise','Fondements Mathématiques Pour l’IA'
    ],
}



ENSEIGNANTS = [
    'Dr. S. LAMROUS', 'Pr. L. ATCHONOUGLO', 'Mr. K. MEBA',
    'Mr. O. APEKE', 'Dr. H. BOROZE',
    'Mme. J. GBEDEVI', 'Pr. L. DUBOIS','Mr. K. PINDRA', 'Dr. R. HOLLWECK',
    'Mme. S. MANIER '
]


UES = ['ANG2128', 'DRT2120', '1INF2120', '1INF2122', '1MGT2121','1MTH2129','2INF2120','2INF2122','2MGT2121','2MTH2129']
UE_CREDITS_MAP = {
    'ANG2128': 2, 'DRT2120': 2, '1INF2120': 4, '1INF2122': 4, '1MGT2121': 3,
    '1MTH2129': 4, '2INF2120': 4, '2INF2122': 4, '2MGT2121': 3, '2MTH2129': 4
}
NIVEAUX = ['L1', 'L2', 'L3', 'M1', 'M2']
ANNEE_ACADEMIQUE = "2025-2026"

NOMBRE_ETUDIANTS = 500

profs_melanges = list(ENSEIGNANTS)
random.shuffle(profs_melanges)

UE_ENSEIGNANT_MAP = dict(zip(UES, profs_melanges))
# ======================================================
# 2. GÉNÉRATION DES DONNÉES
# ======================================================

def generate_epl_data():

    # Mapping Filière → Département
    filiere_departement = {
        filiere: dep
        for dep, filieres in STRUCTURE_EPL.items()
        for filiere in filieres
    }

    final_data = []

    for i in range(1, NOMBRE_ETUDIANTS + 1):
        matricule = f"EPL-{i:04d}"

        genre = random.choice(['M', 'F'])
        prenom = fake.first_name_male() if genre == 'M' else fake.first_name_female()
        nom = fake.last_name().upper()
        

        age = random.randint(19, 26)
        date_naissance = fake.date_of_birth(
            minimum_age=age,
            maximum_age=age
        ).strftime('%Y-%m-%d')

        filiere = random.choice(list(filiere_departement.keys()))
        departement = filiere_departement[filiere]
        niveau = random.choice(NIVEAUX)

        matieres = MATIERES_PAR_FILIERE[filiere][:10]
        
        for matiere, ue in zip(matieres, UES):

            enseignant_fixe = UE_ENSEIGNANT_MAP[ue]
            credits = UE_CREDITS_MAP[ue]

            note_ds = round(np.clip(np.random.normal(11.5, 3.5), 0, 20))
            note_partielle = round(np.clip(np.random.normal(12.5, 3), 0, 20))

            final_data.append({
                'Matricule': matricule,
                'Nom': nom,              # Nouveau champ
                'Prenoms': prenom,
                'Genre': genre,
                'Age': age,
                'Date_Naissance': date_naissance,
                'Departement': departement,
                'Filiere': filiere,
                'Niveau': niveau,
                'Annee_Academique': ANNEE_ACADEMIQUE,
                'UE': ue,
                'Credits': credits,
                'Matiere': matiere,
                'Departement_Matiere': departement,
                'Enseignant': enseignant_fixe,
                'Note_DS': note_ds,
                'Note_Partielle': note_partielle
            })

    return pd.DataFrame(final_data)

# ======================================================
# 3. EXPORT CSV
# ======================================================

if __name__ == "__main__":
    df = generate_epl_data()
    file_path = "simulated_grades_v10_clean.csv"
    df.to_csv(file_path, index=False)

    print(f"✅ Données générées avec succès : {len(df)} lignes")
    print(f"📁 Fichier créé : {file_path}")
