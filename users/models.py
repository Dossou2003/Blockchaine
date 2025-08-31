from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    """Profil utilisateur étendu pour le trading"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Informations de trading
    is_demo_mode = models.BooleanField(default=True, verbose_name="Mode démo")
    current_balance = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        default=10000.00,
        verbose_name="Solde actuel"
    )
    initial_balance = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        default=10000.00,
        verbose_name="Solde initial"
    )
    
    # Préférences de trading
    preferred_symbols = models.JSONField(
        default=list, 
        blank=True,
        verbose_name="Symboles préférés"
    )
    risk_tolerance = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Faible'),
            ('medium', 'Moyen'),
            ('high', 'Élevé'),
        ],
        default='medium',
        verbose_name="Tolérance au risque"
    )
    
    # Paramètres de notification
    email_notifications = models.BooleanField(default=True, verbose_name="Notifications email")
    push_notifications = models.BooleanField(default=True, verbose_name="Notifications push")
    trading_alerts = models.BooleanField(default=True, verbose_name="Alertes de trading")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Modifié le")
    
    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Profil de {self.user.username}"
    
    def get_total_profit_loss(self):
        """Calculer le profit/perte total"""
        return self.current_balance - self.initial_balance
    
    def get_profit_loss_percentage(self):
        """Calculer le pourcentage de profit/perte"""
        if self.initial_balance > 0:
            return ((self.current_balance - self.initial_balance) / self.initial_balance) * 100
        return 0.0


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Créer automatiquement un profil lors de la création d'un utilisateur"""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Sauvegarder automatiquement le profil lors de la mise à jour d'un utilisateur"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
