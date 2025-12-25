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
        'Architecture Logicielle', 'Programmation Orientée Objet',
        'Test et Validation', 'Développement Mobile', 'Cloud Computing'
    ],
    'IA Big Data': [
        'Machine Learning', 'Deep Learning', 'Analyse Statistique',
        'Bases de Données NoSQL', 'Visualisation de Données'
    ],
    'SCOM': [
        'Réseaux Avancés', 'Cybersécurité', 'Administration Système',
        'Télécommunications', 'Sécurité des Réseaux'
    ],
    'GCI': [
        'Résistance des Matériaux', 'Calcul de Structures', 'Topographie Avancée'
    ],
    'GCB': [
        'Gestion de Chantier', 'Droit de la Construction',
        'Matériaux de Construction Écologiques'
    ],
    'ERI': [
        'Onduleurs et Convertisseurs', 'Efficacité Énergétique', 'Micro-réseaux'
    ],
    'ERE': [
        "Évaluation des Ressources Solaires", "Économie de l'Énergie",
        'Intégration au Réseau'
    ],
}

MATIERES_TRANSVERSALES = [
    'Mathématiques Appliquées',
    'Algorithmique & Structures de Données (Base)',
    'Anglais Technique',
    'Entrepreneuriat',
    'Éthique et Société'
]

ENSEIGNANTS = [
    'Dr. K. Dupont', 'Pr. L. Traore', 'Mme. S. Diallo',
    'Mr. O. Konare', 'Dr. H. Kouassi',
    'Mme. A. Kamara', 'Pr. J. Dubois'
]


UES = ['UE1', 'UE2', 'UE3', 'UE4', 'UE_Transverse']
NIVEAUX = ['L1', 'L2', 'L3', 'M1', 'M2']
ANNEE_ACADEMIQUE = "2025-2026"

NOMBRE_ETUDIANTS = 1200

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
        nom_prenoms = f"{nom} {prenom}"

        age = random.randint(19, 26)
        date_naissance = fake.date_of_birth(
            minimum_age=age,
            maximum_age=age
        ).strftime('%Y-%m-%d')

        filiere = random.choice(list(filiere_departement.keys()))
        departement = filiere_departement[filiere]
        niveau = random.choice(NIVEAUX)

        matieres = MATIERES_PAR_FILIERE[filiere] + MATIERES_TRANSVERSALES
        matieres = random.sample(matieres, k=min(len(matieres), random.randint(6, 10)))

        

        for matiere in matieres:

            if matiere in MATIERES_TRANSVERSALES:
                ue = 'UE_Transverse'
                departement_matiere = 'Transversal'
            else:
                ue = random.choice([u for u in UES if u != 'UE_Transverse'])
                departement_matiere = departement

            note_ds = round(np.clip(np.random.normal(11.5, 3.5), 0, 20))
            note_partielle = round(np.clip(np.random.normal(12.5, 3), 0, 20))

            final_data.append({
                'Matricule': matricule,
                'Nom_Prenoms': nom_prenoms,
                'Genre': genre,
                'Age': age,
                'Date_Naissance': date_naissance,
                'Departement': departement,
                'Filiere': filiere,
                'Niveau': niveau,
                'Annee_Academique': ANNEE_ACADEMIQUE,
                'UE': ue,
                'Matiere': matiere,
                'Departement_Matiere': departement_matiere,
                'Enseignant': random.choice(ENSEIGNANTS),
                'Note_DS': note_ds,
                'Note_Partielle': note_partielle
            })

    return pd.DataFrame(final_data)

# ======================================================
# 3. EXPORT CSV
# ======================================================

if __name__ == "__main__":
    df = generate_epl_data()
    file_path = "simulated_grades_v9_clean.csv"
    df.to_csv(file_path, index=False)

    print(f"✅ Données générées avec succès : {len(df)} lignes")
    print(f"📁 Fichier créé : {file_path}")
