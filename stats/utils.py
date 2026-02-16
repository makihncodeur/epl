import pandas as pd
from django.db import transaction
from stats.models import Departement, Etudiant, Matiere, Note, Filiere, Professeur

def process_and_save_data(csv_file):
    try:
        df = pd.read_csv(csv_file)
        # Nettoyage rapide
        df['Date_Naissance'] = pd.to_datetime(df['Date_Naissance']).dt.strftime('%Y-%m-%d')
        df['Enseignant'] = df['Enseignant'].fillna('Inconnu').str.strip()
    except Exception as e:
        return False, f"Erreur lecture : {e}"

    try:
        with transaction.atomic():
            # 1. PRÉ-CHARGEMENT (Cache en mémoire)
            # On récupère tout l'existant une seule fois pour éviter les requêtes en boucle
            depts_cache = {d.nom: d for d in Departement.objects.all()}
            profs_cache = {p.nom: p for p in Professeur.objects.all()}
            filieres_cache = {f"{f.nom}|{f.departement.nom}": f for f in Filiere.objects.select_related('departement').all()}
            etudiants_cache = {e.matricule: e for e in Etudiant.objects.all()}

            # 2. BULK CREATE POUR LES PARENTS (Profs et Départements)
            # On identifie ce qui manque
            nouveaux_profs_noms = set(df['Enseignant'].unique()) - set(profs_cache.keys())
            if nouveaux_profs_noms:
                Professeur.objects.bulk_create([Professeur(nom=n) for n in nouveaux_profs_noms])
                profs_cache = {p.nom: p for p in Professeur.objects.all()} # Update cache

            # 3. GESTION DES ÉTUDIANTS (Uniquement les nouveaux)
            # On groupe par matricule pour ne pas traiter 10 fois le même étudiant
            df_unique_students = df.drop_duplicates(subset=['Matricule'])
            new_etudiants_list = []

            for _, row in df_unique_students.iterrows():
                if row['Matricule'] not in etudiants_cache:
                    # Sécurité Département
                    d_nom = row['Departement']
                    if d_nom not in depts_cache:
                        depts_cache[d_nom] = Departement.objects.create(nom=d_nom)
                    
                    # Sécurité Filière
                    f_key = f"{row['Filiere']}|{d_nom}"
                    if f_key not in filieres_cache:
                        filieres_cache[f_key] = Filiere.objects.create(nom=row['Filiere'], departement=depts_cache[d_nom])
                    
                    new_etudiants_list.append(Etudiant(
                        matricule=row['Matricule'],
                        nom=row['Nom'],
                        prenoms=row['Prenoms'],
                        genre=str(row['Genre']).upper()[0] if row['Genre'] else 'M',
                        age=int(row['Age']),
                        reference_bulletin=f"REF-{row['Matricule']}-{row['Annee_Academique']}",
                        date_naissance=row['Date_Naissance'],
                        niveau=row['Niveau'],
                        annee_academique=row['Annee_Academique'],
                        filiere=filieres_cache[f_key]
                    ))
            
            if new_etudiants_list:
                Etudiant.objects.bulk_create(new_etudiants_list)
                etudiants_cache = {e.matricule: e for e in Etudiant.objects.all()} # Update cache

            # 4. GESTION DES MATIÈRES
            # On utilise un cache pour éviter get_or_create qui est lent
            matieres_cache = {(m.nom, m.departement.nom): m for m in Matiere.objects.select_related('departement').all()}
            
            # 5. IMPORTATION MASSIVE DES NOTES
            new_notes = []
            for _, row in df.iterrows():
                # On récupère les objets depuis le cache mémoire (vitesse éclair)
                etu = etudiants_cache.get(row['Matricule'])
                dept_mat_nom = row.get('Departement_Matiere', row['Departement'])
                
                # Création/Récupération de la matière si absente du cache
                m_key = (row['Matiere'], dept_mat_nom)
                if m_key not in matieres_cache:
                    d_obj, _ = Departement.objects.get_or_create(nom=dept_mat_nom)
                    mat_obj = Matiere.objects.create(
                        nom=row['Matiere'], 
                        departement=d_obj, 
                        ue=row['UE'], 
                        credits= row['Credits'],
                        enseignant=row['Enseignant']
                    )
                    matieres_cache[m_key] = mat_obj
                
                mat = matieres_cache[m_key]

                new_notes.append(Note(
                    etudiant=etu,
                    matiere=mat,
                    note_ds=float(row['Note_DS']),
                    note_partielle=float(row['Note_Partielle']),
                    
                ))

            # On envoie tout en paquets de 500 pour ne pas saturer la mémoire SQL
            Note.objects.bulk_create(new_notes, batch_size=500, ignore_conflicts=True)

        return True, f"Importation éclair réussie : {len(new_notes)} lignes traitées."

    except Exception as e:
        return False, f"Erreur lors de la sauvegarde : {e}"