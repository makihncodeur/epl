

from django.db.models import Avg, StdDev, Count, Q, F, FloatField,When, IntegerField
from stats.models import Note, Matiere
from .models import Filiere
import numpy as np

# Poids pour le calcul de la note finale
WEIGHT_DS = 0.4
WEIGHT_PARTIEL = 0.6

def calculate_quartiles(notes_list):
    """Calcule Q1, Médiane (Q2), et Q3 pour une liste de notes."""
    if not notes_list:
        return {'Q1': 0.0, 'Q2': 0.0, 'Q3': 0.0}
    notes = np.array(notes_list)
    return {
        'Q1': np.percentile(notes, 25),
        'Q2': np.percentile(notes, 50), 
        'Q3': np.percentile(notes, 75)
    }

def calculate_final_note(queryset):
    """ Calcule la note finale pondérée (40% DS, 60% Partiel). """
    return queryset.annotate(
        # Utilisation de F() pour calculer la Note Finale directement dans la requête SQL
        note_finale=(
            F('note_ds') * WEIGHT_DS + F('note_partielle') * WEIGHT_PARTIEL
        )
    )

def get_general_stats():
    
    # 1. Préparer les notes finales
    notes_with_finale = calculate_final_note(Note.objects.all())
    
    # 2. Définir les champs de regroupement (PAR FILIÈRE)
    grouping_fields = [
        'etudiant__filiere__departement__nom', # Département contenant la Filière
        'etudiant__filiere__nom'              # Nom de la Filière (le nouveau regroupement)
    ]
    stat_key_dept = 'etudiant__filiere__departement__nom'
    stat_key_name = 'etudiant__filiere__nom'
    
    # 3. Regroupement et agrégation
    stats_queryset = notes_with_finale.values(*grouping_fields).annotate(
        Avg_Finale=Avg('note_finale'),
        Avg_DS=Avg('note_ds'),
        Avg_Partielle=Avg('note_partielle'),
        StdDev=StdDev('note_finale'),
        Total_Etudiants=Count('id'),
        Reussite=Count('id', filter=Q(note_finale__gte=10.0))
    ).order_by(stat_key_dept, stat_key_name)
    
    # 4. Traitement des quartiles et mise en forme finale
    final_stats = []
    
    for item in stats_queryset:
        filter_kwargs = {
            stat_key_dept: item[stat_key_dept],
            stat_key_name: item[stat_key_name],
        }
        
        # Récupérer les notes finales brutes pour le calcul des quartiles (numpy)
        raw_notes = notes_with_finale.filter(**filter_kwargs).values_list('note_finale', flat=True)
        notes_array = np.array(list(raw_notes))
        
        # Calcul des Quartiles
        q1 = np.percentile(notes_array, 25)
        q2 = np.percentile(notes_array, 50) 
        q3 = np.percentile(notes_array, 75)
        
        taux_reussite = (item['Reussite'] / item['Total_Etudiants']) * 100 if item['Total_Etudiants'] > 0 else 0
        
        final_stats.append({
            'Departement': item[stat_key_dept],
            'Filiere': item[stat_key_name], # NOUVELLE CLEF
            'Moyenne_Finale': f"{item['Avg_Finale']:.2f}",
            'Moyenne_DS': f"{item['Avg_DS']:.2f}",
            'Moyenne_Partielle': f"{item['Avg_Partielle']:.2f}",
            'Ecart_Type': f"{item['StdDev']:.2f}" if item['StdDev'] is not None else "N/A",
            'Q1': f"{q1:.2f}",
            'Q2_Mediane': f"{q2:.2f}",
            'Q3': f"{q3:.2f}",
            'Taux_Reussite': f"{taux_reussite:.1f}",
        })
        
    return final_stats

def get_gender_stats_by_filiere():
    """Calcule la Moyenne Finale des notes par Filière et par Genre."""

    # Assurez-vous d'avoir la fonction calculate_final_note() définie et importée
    notes_with_final_grade = calculate_final_note(Note.objects.all())

    stats_genre = notes_with_final_grade.values(
        # CHANGEMENT: Regrouper par le nom de la Filière de l'étudiant
        'etudiant__filiere__nom', 
        'etudiant__genre'
    ).annotate(
        moyenne_genre_finale=Avg('note_finale') 
    ).order_by('etudiant__filiere__nom', 'etudiant__genre')

    return [
        {
            'Filiere': stat['etudiant__filiere__nom'], # Clé Filiere pour le traitement en JS
            'Genre': stat['etudiant__genre'],
            'Moyenne': round(stat['moyenne_genre_finale'], 2) 
        }
        for stat in stats_genre
    ]

def get_raw_notes_for_visualization_by_filiere():
    """Récupère toutes les NOTES FINALES brutes, regroupées par Filière, pour les boxplots."""

    filieres = Filiere.objects.all() # CHANGEMENT: Itérer sur toutes les filières
    raw_notes_data = {}

    for filiere in filieres:
        # CHANGEMENT: Filtrer les notes pour les étudiants de cette filière
        notes_with_final_grade = calculate_final_note(
            Note.objects.filter(etudiant__filiere=filiere)
        )
        final_notes_list = list(notes_with_final_grade.values_list('note_finale', flat=True))
        
        # CHANGEMENT: Clé = Nom de la Filière
        raw_notes_data[filiere.nom] = final_notes_list 

    return raw_notes_data

def get_performance_by_level():
    """Calcule la moyenne, le taux de réussite et l'effectif par Niveau (L1, L2, etc.)"""
    
    # 1. Obtenir les notes avec la note finale calculée
    notes_with_finale = calculate_final_note(Note.objects.all())
    
    # 2. Regroupement par Niveau de l'étudiant
    stats_niveau = notes_with_finale.values('etudiant__niveau').annotate(
        moyenne_generale=Avg('note_finale'),
        total_notes=Count('id'),
        reussite=Count('id', filter=Q(note_finale__gte=10.0)),
        # On compte les étudiants uniques pour l'effectif du diagramme circulaire
        effectif_etudiants=Count('etudiant', distinct=True)
    ).order_by('etudiant__niveau')
    
    results = []
    for item in stats_niveau:
        niveau_nom = item['etudiant__niveau'] or "Non défini"
        total = item['total_notes']
        taux = (item['reussite'] / total * 100) if total > 0 else 0
        
        results.append({
            'Niveau': niveau_nom,
            'Moyenne': round(item['moyenne_generale'], 2) if item['moyenne_generale'] else 0,
            'Taux': round(taux, 1),
            'Effectif': item['effectif_etudiants']
        })
        
    return results

def get_ue_performance_stats():
    """ 
    Groupe les statistiques par CODE UE uniquement pour éviter 
    les doublons dus aux départements ou aux noms.
    """
    
    # On part du modèle Note pour agréger par le code UE de la matière liée
    stats = Note.objects.values(
        code_ue=F('matiere__ue'), 
        nom_ue=F('matiere__nom'),
        prof=F('matiere__enseignant')
    ).annotate(
        moyenne_globale=Avg(F('note_ds') * 0.4 + F('note_partielle') * 0.6),
        total_etudiants=Count('etudiant', distinct=True) # Compte les étudiants uniques
    ).order_by('-moyenne_globale')

    # Conversion en liste propre pour le template
    ue_stats_clean = []
    for item in stats:
        ue_stats_clean.append({
            'ue': item['code_ue'],
            'nom': item['nom_ue'],
            'enseignant': item['prof'],
            'moyenne_globale': item['moyenne_globale'] or 0,
            'total_etudiants': item['total_etudiants']
        })
        
    return ue_stats_clean