import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction
from stats.models import Departement, Etudiant, Matiere, Note

# Assurez-vous que le nom du fichier correspond au nom que vous avez généré
CSV_FILE_PATH = 'simulated_grades_data.csv'

class Command(BaseCommand):
    help = 'Imports student grades data from the simulated_grades_data.csv file.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE(f"Démarrage de l'importation de {CSV_FILE_PATH}..."))

        try:
            # 1. Lecture du fichier CSV avec Pandas
            df = pd.read_csv(CSV_FILE_PATH)
        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f"Erreur: Fichier '{CSV_FILE_PATH}' non trouvé. Assurez-vous qu'il est à la racine du projet."))
            return

        total_notes = len(df)
        notes_creees = 0
        
        # Utiliser une transaction pour garantir que toutes les opérations réussissent ou échouent ensemble
        with transaction.atomic():
            for index, row in df.iterrows():
                # --- 2. Création ou Récupération du Département ---
                departement, _ = Departement.objects.get_or_create(
                    nom=row['Departement']
                )

                # --- 3. Création ou Récupération de l'Étudiant ---
                etudiant, created_etudiant = Etudiant.objects.get_or_create(
                    matricule=row['Matricule'],
                    defaults={
                        'nom_prenoms': row['Nom_Prenoms'],
                        'genre': row['Genre'],
                        'age': row['Age'],
                        'departement': departement
                    }
                )
                
                # --- 4. Création ou Récupération de la Matière ---
                matiere, created_matiere = Matiere.objects.get_or_create(
                    nom=row['Matiere'],
                    departement=departement,
                    defaults={
                        'ue': row['UE'],
                        'enseignant': row['Enseignant']
                    }
                )

                # --- 5. Création de la Note ---
                # On utilise update_or_create ici pour éviter les erreurs si la même note
                # est présente plusieurs fois dans le CSV (basé sur unique_together)
                note_obj, created_note = Note.objects.update_or_create(
                    etudiant=etudiant,
                    matiere=matiere,
                    defaults={'note': row['Note']}
                )
                
                if created_note:
                    notes_creees += 1

                # Affichage de la progression
                if (index + 1) % 500 == 0:
                    self.stdout.write(f"  -> {index + 1}/{total_notes} notes traitées...")


        self.stdout.write(self.style.SUCCESS(f"\n✅ Importation terminée avec succès!"))
        self.stdout.write(f"   - Notes importées : {notes_creees}")
        self.stdout.write(f"   - Étudiants uniques : {Etudiant.objects.count()}")
        self.stdout.write(f"   - Matières uniques : {Matiere.objects.count()}")