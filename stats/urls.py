from django.urls import path
from . import views

urlpatterns = [
    # L'URL racine de l'application 'stats' sera mappée à la vue du tableau de bord
    path('', views.dashboard_view, name='dashboard'),
    path('upload/', views.upload_data_view, name='upload_data'),
    path('etudiants/', views.student_list_view, name='student_list'),
    path('etudiants/<int:pk>/', views.student_detail_view, name='student_detail'),
    path('export/', views.export_data_page, name='export_csv'),
    path('etudiants/<int:pk>/export/pdf/', views.export_bulletin_pdf, name='export_bulletin_pdf'),
    
]