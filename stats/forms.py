from django import forms

class CSVUploadForm(forms.Form):
    # Champ de type fichier, acceptant uniquement les CSV (.csv)
    csv_file = forms.FileField(
        label='Sélectionner le fichier CSV des notes',
        help_text='Taille max : 50MB. Format attendu : CSV.',
        widget=forms.FileInput(attrs={'accept': '.csv'})
    )