from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import UserProfile


class UserRegistrationSerializer(serializers.Serializer):
    """Sérialiseur pour l'inscription des utilisateurs"""
    username = serializers.CharField(max_length=150, min_length=3)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=30, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=30, required=False, allow_blank=True)
    risk_tolerance = serializers.ChoiceField(
        choices=[
            ('low', 'Faible'),
            ('medium', 'Moyen'),
            ('high', 'Élevé'),
        ],
        default='medium',
        required=False
    )
    max_position_size = serializers.DecimalField(
        max_digits=5, decimal_places=2, default=5.00, min_value=1.00, max_value=100.00, required=False
    )
    max_daily_loss = serializers.DecimalField(
        max_digits=5, decimal_places=2, default=2.00, min_value=0.50, max_value=20.00, required=False
    )
    max_drawdown = serializers.DecimalField(
        max_digits=5, decimal_places=2, default=10.00, min_value=1.00, max_value=50.00, required=False
    )
    
    def validate_username(self, value):
        """Valider l'unicité du nom d'utilisateur"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value
    
    def validate_email(self, value):
        """Valider l'unicité de l'email"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Cet email est déjà utilisé.")
        return value
    
    def validate_password(self, value):
        """Valider la force du mot de passe"""
        validate_password(value)
        return value
    
    def validate(self, data):
        """Validation croisée des mots de passe"""
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        return data


class UserLoginSerializer(serializers.Serializer):
    """Sérialiseur pour la connexion des utilisateurs"""
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)
    
    def validate_username(self, value):
        """Valider que le nom d'utilisateur n'est pas vide"""
        if not value.strip():
            raise serializers.ValidationError("Le nom d'utilisateur ne peut pas être vide.")
        return value


class UserProfileSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le profil utilisateur"""
    user = serializers.ReadOnlyField(source='user.username')
    current_balance = serializers.ReadOnlyField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'is_demo_mode', 'current_balance', 'initial_balance',
            'risk_tolerance', 'preferred_symbols', 'email_notifications',
            'push_notifications', 'trading_alerts', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour du profil"""
    class Meta:
        model = UserProfile
        fields = [
            'risk_tolerance', 'preferred_symbols', 'email_notifications',
            'push_notifications', 'trading_alerts'
        ]
    
    def validate_risk_tolerance(self, value):
        """Valider la tolérance au risque"""
        if value not in ['low', 'medium', 'high']:
            raise serializers.ValidationError("Tolérance au risque invalide.")
        return value


class PasswordChangeSerializer(serializers.Serializer):
    """Sérialiseur pour le changement de mot de passe"""
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate_current_password(self, value):
        """Valider le mot de passe actuel"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Le mot de passe actuel est incorrect.")
        return value
    
    def validate_new_password(self, value):
        """Valider la force du nouveau mot de passe"""
        validate_password(value)
        return value
    
    def validate(self, data):
        """Validation croisée des nouveaux mots de passe"""
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError("Les nouveaux mots de passe ne correspondent pas.")
        return data


class UserSettingsSerializer(serializers.Serializer):
    """Sérialiseur pour les paramètres utilisateur"""
    email_notifications = serializers.BooleanField(default=True)
    push_notifications = serializers.BooleanField(default=True)
    trading_alerts = serializers.BooleanField(default=True)
    market_updates = serializers.BooleanField(default=True)
    language = serializers.ChoiceField(
        choices=[
            ('fr', 'Français'),
            ('en', 'English'),
            ('es', 'Español'),
        ],
        default='fr'
    )
    timezone = serializers.CharField(max_length=50, default='UTC')
    theme = serializers.ChoiceField(
        choices=[
            ('light', 'Clair'),
            ('dark', 'Sombre'),
            ('auto', 'Automatique'),
        ],
        default='auto'
    )
