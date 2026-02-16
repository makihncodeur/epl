from django.db import models
from django.db.models import Avg, F, FloatField

# =====================================================
# 1. MODÈLE DÉPARTEMENT
# =====================================================

class Departement(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Département"
        verbose_name_plural = "Départements"
        ordering = ['nom']

    def __str__(self):
        return self.nom


# =====================================================
# 2. MODÈLE FILIÈRE
# =====================================================

class Filiere(models.Model):
    nom = models.CharField(max_length=100)
    departement = models.ForeignKey(
        Departement,
        on_delete=models.CASCADE,
        related_name='filieres'
    )

    class Meta:
        verbose_name = "Filière"
        verbose_name_plural = "Filières"
        unique_together = ('nom', 'departement')
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} ({self.departement.nom})"


# =====================================================
# 3. MODÈLE ÉTUDIANT
# =====================================================

class Etudiant(models.Model):

    GENRE_CHOICES = (
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    )

    NIVEAU_CHOICES = (
        ('L1', 'Licence 1'),
        ('L2', 'Licence 2'),
        ('L3', 'Licence 3'),
        ('M1', 'Master 1'),
        ('M2', 'Master 2'),
    )

    matricule = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=100)        # Séparé
    prenoms = models.CharField(max_length=150)

    genre = models.CharField(max_length=1, choices=GENRE_CHOICES)
    age = models.PositiveIntegerField()
    date_naissance = models.DateField(null=True, blank=True)

    filiere = models.ForeignKey(
        Filiere,
        on_delete=models.CASCADE,
        related_name='etudiants'
    )

    niveau = models.CharField(
        max_length=2,
        choices=NIVEAU_CHOICES
    )

    annee_academique = models.CharField(
        max_length=9,
        default='2025-2026'
    )
    reference_bulletin = models.CharField(
    max_length=30,
    unique=True,
    blank=True
)

    class Meta:
        ordering = ['matricule']

    def __str__(self):
        return f"{self.matricule} - {self.nom} {self.prenoms}"

    # -----------------------------
    # Département dérivé de la filière
    # -----------------------------
    @property
    def departement(self):
        return self.filiere.departement

    # -----------------------------
    # Moyenne générale pondérée
    # -----------------------------
    @property
    def moyenne_generale_finale(self):
        """
        Calcule la moyenne générale de l'étudiant :
        40% DS + 60% Partiel
        """
        WEIGHT_DS = 0.4
        WEIGHT_PARTIEL = 0.6

        moyenne = self.notes.annotate(
            note_finale=(
                F('note_ds') * WEIGHT_DS +
                F('note_partielle') * WEIGHT_PARTIEL
            )
        ).aggregate(
            moyenne=Avg('note_finale', output_field=FloatField())
        )['moyenne']

        return round(moyenne, 2) if moyenne is not None else 0.0
    def save(self, *args, **kwargs):
        if not self.reference_bulletin:
         self.reference_bulletin = f"EPL-{self.matricule}-20252026"
         super().save(*args, **kwargs)

# =====================================================
# 4. MODÈLE MATIÈRE
# =====================================================

class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    ue = models.CharField(max_length=50)
    credits = models.IntegerField(default=3)
    enseignant = models.CharField(max_length=100)

    departement = models.ForeignKey(
        Departement,
        on_delete=models.CASCADE,
        related_name='matieres'
    )

    class Meta:
        unique_together = ('nom', 'departement')
        ordering = ['ue', 'nom']

    def __str__(self):
        return f"{self.nom} ({self.ue})"


class Professeur(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom

# =====================================================
# 5. MODÈLE NOTE
# =====================================================

class Note(models.Model):
    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE,
        related_name='notes'
    )
    matiere = models.ForeignKey(
        Matiere,
        on_delete=models.CASCADE,
        related_name='notes'
    )
    

    note_ds = models.FloatField(verbose_name="Note Devoir Surveillé")
    note_partielle = models.FloatField(verbose_name="Note Partielle")
    enseignant = models.CharField(max_length=100, null=True, blank=True) 
    class Meta:
        unique_together = ('etudiant', 'matiere')
        ordering = ['matiere__nom']

    def __str__(self):
        return f"{self.etudiant.matricule} - {self.matiere.nom}"

