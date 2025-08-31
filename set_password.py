#!/usr/bin/env python
"""
Script pour définir le mot de passe de l'utilisateur trader
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trading_ai_platform.settings')
django.setup()

from django.contrib.auth.models import User

def set_trader_password():
    """Définir le mot de passe pour l'utilisateur trader"""
    try:
        # Récupérer l'utilisateur trader
        user = User.objects.get(username='trader')
        
        # Définir le mot de passe (changez 'Trader123!' par ce que vous voulez)
        password = 'Trader123!'
        user.set_password(password)
        user.save()
        
        print(f"✅ Mot de passe défini avec succès pour l'utilisateur 'trader'")
        print(f"📝 Username: trader")
        print(f"🔑 Password: {password}")
        print(f"🌐 Accédez à l'admin: http://127.0.0.1:8000/admin/")
        
    except User.DoesNotExist:
        print("❌ L'utilisateur 'trader' n'existe pas")
        print("💡 Créons-le...")
        
        # Créer l'utilisateur trader
        user = User.objects.create_user(
            username='trader',
            email='trader@example.com',
            password='Trader123!',
            first_name='Trader',
            last_name='AI',
            is_staff=True,
            is_superuser=True
        )
        
        print(f"✅ Utilisateur 'trader' créé avec succès")
        print(f"📝 Username: trader")
        print(f"🔑 Password: Trader123!")
        print(f"🌐 Accédez à l'admin: http://127.0.0.1:8000/admin/")

if __name__ == '__main__':
    set_trader_password()
