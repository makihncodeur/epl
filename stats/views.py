from django.shortcuts import render, redirect, get_object_or_404

from generate_data import ANNEE_ACADEMIQUE
from .analytics import get_general_stats, get_raw_notes_for_visualization_by_filiere, get_gender_stats_by_filiere,get_performance_by_level,get_ue_performance_stats
from .forms import CSVUploadForm
from django.template.loader import render_to_string
from django.db.models import Avg, F, FloatField,Q,Count, OuterRef, Subquery
from .utils import process_and_save_data
from weasyprint import HTML, CSS
from .models import Etudiant, Filiere, Departement,Note,Matiere,Professeur

import seaborn as sns
from io import BytesIO
from openpyxl.drawing.image import Image as OpenpyxlImage
import matplotlib.pyplot as plt

import base64
from io import BytesIO
import pandas as pd
from django.http import HttpResponse
from django.core.paginator import Paginator # Import indispensable
def dashboard_view(request):
    """
    Récupère toutes les statistiques d'analyse et les envoie au template.
    Inclut désormais la performance des professeurs.
    """
    
    # 1. Récupération des statistiques de base
    general_stats = get_general_stats()
    raw_notes_data = get_raw_notes_for_visualization_by_filiere()
    perf_par_niveau = get_performance_by_level()
    gender_stats_raw = get_gender_stats_by_filiere()
    profs = Professeur.objects.all()
    prof_stats_list = []
    # 2. NOUVEAU : Statistiques des Professeurs (Tableau + Histogramme)
    # On compte combien de matières uniques chaque professeur enseigne
    for p in profs:
        # On compte combien de matières ont ce nom d'enseignant
        count = Matiere.objects.filter(enseignant=p.nom).values('ue').distinct().count()
        if count > 0: # On n'affiche que ceux qui enseignent au moins une matière
            prof_stats_list.append({
                'nom': p.nom,
                'nb_matieres': count
            })
    prof_stats_list = sorted(prof_stats_list, key=lambda x: x['nb_matieres'], reverse=True)[:10]

    # Formattage pour Chart.js (Listes Python)
    prof_names = [p['nom'] for p in prof_stats_list]
    prof_counts = [p['nb_matieres'] for p in prof_stats_list]

    # 3. Traitement des stats de genre
    gender_stats_processed = {}
    for item in gender_stats_raw:
        matiere_nom = item['Filiere']
        genre = item['Genre']
        if matiere_nom not in gender_stats_processed:
            gender_stats_processed[matiere_nom] = {}
        gender_stats_processed[matiere_nom][genre] = item['Moyenne']


    ue_stats = get_ue_performance_stats()
        
    # 4. Contexte complet
    context = {
        "nb_etudiants": Etudiant.objects.count(),
        "nb_professeurs": Professeur.objects.count(),
        "nb_matieres": Matiere.objects.count(),
        "nb_departements": Departement.objects.count(),
        
        # Données Professeurs
        "prof_stats": prof_stats_list, # Pour le tableau
        "prof_names": prof_names,         # Pour l'histogramme (Labels)
        "prof_counts": prof_counts,       # Pour l'histogramme (Données)
        "perf_par_niveau": perf_par_niveau,
        "filiere_par_departement": Departement.objects.annotate(nb_filieres=Count('filieres')),
        "general_stats": general_stats,
        "gender_stats_processed": gender_stats_processed,
        "raw_notes_data": raw_notes_data,
        "page_title": "Tableau de Bord Statistique EPL",

        "ue_stats": ue_stats,
        "ue_names": [item['ue'] for item in ue_stats],
        "ue_averages": [round(item['moyenne_globale'], 2) for item in ue_stats],
    }
    
    return render(request, 'stats/dashboard.html', context)

def upload_data_view(request):
    """Gère l'upload du fichier CSV depuis le frontend."""
    if request.method == 'POST':
        Note.objects.all().delete()
        Etudiant.objects.all().delete()
        Matiere.objects.all().delete()
        Professeur.objects.all().delete()
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            # Récupération de l'objet fichier temporaire
            csv_file = request.FILES['csv_file']

            # Vérification du type MIME pour une sécurité de base
            if not csv_file.name.endswith('.csv'):
                return render(request, 'stats/upload_data.html', {
                    'form': form,
                    'error_message': "Le fichier doit être au format .csv."
                })

            # Traitement et sauvegarde
            success, message = process_and_save_data(csv_file)

            if success:
                # Rediriger vers le tableau de bord après succès
                return redirect('dashboard')
            else:
                # Afficher l'erreur retournée par la fonction d'utilité
                return render(request, 'stats/upload_data.html', {
                    'form': form,
                    'error_message': message
                })
    else:
        # Affichage du formulaire initial
        form = CSVUploadForm()
    
    return render(request, 'stats/upload_data.html', {'form': form})

from django.db.models import Avg, F

def student_list_view(request):
    query = request.GET.get('q')
    sort_by = request.GET.get('sort') # On récupère le paramètre de tri
    
    # 1. Base du queryset avec optimisation
    # Note : On ajoute .annotate() pour pouvoir trier sur la moyenne calculée SQL
    etudiants_queryset = Etudiant.objects.select_related('filiere', 'filiere__departement').annotate(
        moyenne_tri=Avg(
            F('notes__note_ds') * 0.4 + F('notes__note_partielle') * 0.6
        )
    )
    
    # 2. Gestion de la recherche
    if query:
        etudiants_queryset = etudiants_queryset.filter(
            Q(nom__icontains=query) | 
            Q(prenoms__icontains=query) |
            Q(matricule__icontains=query) |
            Q(filiere__nom__icontains=query)
        )

    # 3. Gestion du TRI (NOUVEAU)
    if sort_by == 'moyenne_desc':
        etudiants_queryset = etudiants_queryset.order_by('-moyenne_tri')
    else:
        etudiants_queryset = etudiants_queryset.order_by('matricule')

    # 4. Pagination
    paginator = Paginator(etudiants_queryset, 20) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'etudiants': page_obj,
        'query': query,
        'sort_by': sort_by, # On renvoie l'info au template
        'page_title': "Liste des Étudiants",
    }
    return render(request, 'stats/student_list.html', context)

def student_detail_view(request, pk):
    """Affiche les détails et les notes d'un étudiant spécifique."""
    
    etudiant = get_object_or_404(Etudiant, pk=pk)
    
    # Réutilisation du calcul de la note finale dans la requête pour les détails de chaque note
    WEIGHT_DS = 0.4
    WEIGHT_PARTIEL = 0.6
    
    notes = etudiant.notes.select_related('matiere').annotate(
        note_finale=(
            F('note_ds') * WEIGHT_DS + F('note_partielle') * WEIGHT_PARTIEL
        )
    ).order_by('matiere__nom')
    
    
    context = {
        'etudiant': etudiant,
        'notes': notes,
        
        'moyenne_generale': etudiant.moyenne_generale_finale, 
        'page_title': f"Détails de l'Étudiant : {etudiant.nom} {etudiant.prenoms}",
    }
    return render(request, 'stats/student_detail.html', context)

def export_data_page(request):
    """Gère l'exportation des statistiques incluant le récapitulatif par étudiant."""
    
    if 'download' in request.GET:
        # 1. Récupération des statistiques existantes
        df_filiere = pd.DataFrame(get_general_stats())
        df_genre = pd.DataFrame(get_gender_stats_by_filiere())
        df_niveau = pd.DataFrame(get_performance_by_level())

        # 2. RECTIFICATION : Récapitulatif par Étudiant (Une ligne par personne)
        etudiants = Etudiant.objects.select_related('filiere', 'filiere__departement').all()
        
        stats_filiere = get_general_stats()
        df_filiere = pd.DataFrame(stats_filiere)
        # (Tes autres récupérations df_genre, df_recap...)

        recap_data = []
        for e in etudiants:
            moyenne = e.moyenne_generale_finale  # On utilise ta property existante
            
            # Système d'appréciation automatique
            if moyenne >= 16:
                appreciation = "Très Bien"
            elif moyenne >= 14:
                appreciation = "Bien"
            elif moyenne >= 12:
                appreciation = "Assez Bien"
            elif moyenne >= 10:
                appreciation = "Passable"
            else:
                appreciation = "Médiocre (Ajourné)"

            recap_data.append({
                'Matricule': e.matricule,
                'Nom ': e.nom,
                'Prénoms': e.prenoms,
                'Genre': e.get_genre_display(),
                'Département': e.filiere.departement.nom,
                'Filière': e.filiere.nom,
                'Niveau': e.get_niveau_display(),
                'Moyenne Générale': moyenne,
                'Appréciation': appreciation
            })
        
        df_recap = pd.DataFrame(recap_data)

        # 3. Création du fichier Excel multi-feuilles
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # On met le récapitulatif des étudiants en première feuille (la plus importante)
            df_recap.to_excel(writer, sheet_name='Résultats Étudiants', index=False)
            df_filiere.to_excel(writer, sheet_name='Stats par Filière', index=False)
            df_genre.to_excel(writer, sheet_name='Comparaison Genre', index=False)
            df_niveau.to_excel(writer, sheet_name='Performance Niveau', index=False)

            df_recap.to_excel(writer, sheet_name='Résultats Étudiants', index=False)
            df_filiere.to_excel(writer, sheet_name='Stats par Filière', index=False)
            
            
        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="Rapport_Statistique_EPL.xlsx"'
        return response

    return render(request, 'stats/export_data.html')

   

def get_observation(moyenne):
    """Détermine l'observation textuelle basée sur la moyenne numérique."""
    if moyenne is None:
        return "Résultats incomplets"
    
    moyenne = float(moyenne) # Assurer que c'est un nombre pour les comparaisons

    if moyenne >= 18:
        return "Félicitations du Jury"
    elif moyenne >= 16:
        return "Très Bien"
    elif moyenne >= 14:
        return "Bien"
    elif moyenne >= 12:
        return "Assez Bien"
    elif moyenne >= 10:
        return "Passable"
    else:
        return "Échec / Redoublement"

def export_bulletin_pdf(request, pk):
    """Génère le bulletin de notes d'un étudiant en PDF."""
    
    etudiant = get_object_or_404(Etudiant, pk=pk)
    
    # 1. Récupérer les notes de l'étudiant
    # Utiliser une propriété ou annoter pour avoir 'note_finale'
    notes_etudiant = etudiant.notes.annotate(
        note_finale=F('note_ds') * 0.4 + F('note_partielle') * 0.6
    ).all()
    
    # 2. Calculer la moyenne générale (si non déjà disponible)
    moyenne_generale_result = notes_etudiant.aggregate(Avg('note_finale'))
    moyenne_generale = moyenne_generale_result['note_finale__avg'] if moyenne_generale_result['note_finale__avg'] is not None else 0
    observation = get_observation(moyenne_generale)
    reference = f"EPL-{etudiant.matricule}-{ANNEE_ACADEMIQUE.replace('/', '')}"
    
    context = {
        'etudiant': etudiant,
        'notes_etudiant': notes_etudiant,
        'moyenne_generale': moyenne_generale,
        'observation': observation,
        'page_title': f"Bulletin - {etudiant.nom} {etudiant.prenoms}"
    }

    # 3. Rendre le template HTML avec le contexte
    html_string = render_to_string('stats/bulletin_pdf.html', context)

    # 4. Générer le PDF
    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf_file = html.write_pdf()

    # 5. Créer la réponse HTTP
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="Bulletin_{etudiant.matricule}.pdf"'
    
    return response

