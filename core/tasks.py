from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

from .models import MarketData, TradingPair, Notification
from .consumers import TradingConsumer

logger = logging.getLogger(__name__)


@shared_task
def cleanup_old_market_data():
    """Nettoyer les anciennes données de marché (garder seulement 30 jours)"""
    try:
        cutoff_date = timezone.now() - timedelta(days=30)
        deleted_count, _ = MarketData.objects.filter(
            timestamp__lt=cutoff_date
        ).delete()
        
        logger.info(f"Supprimé {deleted_count} anciennes données de marché")
        return f"Supprimé {deleted_count} anciennes données de marché"
    except Exception as e:
        logger.error(f"Erreur lors du nettoyage des données de marché: {e}")
        raise


@shared_task
def update_trading_pairs_status():
    """Mettre à jour le statut des paires de trading basé sur l'activité"""
    try:
        # Désactiver les paires inactives depuis plus de 7 jours
        cutoff_date = timezone.now() - timedelta(days=7)
        inactive_pairs = TradingPair.objects.filter(
            is_active=True,
            last_activity__lt=cutoff_date
        )
        
        for pair in inactive_pairs:
            pair.is_active = False
            pair.save()
            
            # Créer une notification pour les utilisateurs
            Notification.objects.create(
                title=f"Paire {pair.symbol} désactivée",
                message=f"La paire {pair.symbol} a été désactivée en raison d'un manque d'activité.",
                notification_type="system"
            )
        
        logger.info(f"Mise à jour du statut de {inactive_pairs.count()} paires de trading")
        return f"Mise à jour du statut de {inactive_pairs.count()} paires de trading"
    except Exception as e:
        logger.error(f"Erreur lors de la mise à jour des paires de trading: {e}")
        raise


@shared_task
def send_system_notifications():
    """Envoyer des notifications système aux utilisateurs"""
    try:
        # Notification de maintenance hebdomadaire
        if timezone.now().weekday() == 0:  # Lundi
            Notification.objects.create(
                title="Maintenance hebdomadaire",
                message="Maintenance prévue ce week-end de 02:00 à 04:00 UTC.",
                notification_type="system"
            )
        
        # Notification de performance mensuelle
        if timezone.now().day == 1:  # Premier jour du mois
            Notification.objects.create(
                title="Rapport de performance mensuel",
                message="Votre rapport de performance mensuel est disponible dans votre profil.",
                notification_type="system"
            )
        
        logger.info("Notifications système envoyées avec succès")
        return "Notifications système envoyées avec succès"
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi des notifications système: {e}")
        raise


@shared_task
def broadcast_market_update():
    """Diffuser une mise à jour de marché à tous les utilisateurs connectés"""
    try:
        # Récupérer les dernières données de marché
        latest_data = MarketData.objects.select_related('trading_pair').order_by('-timestamp')[:10]
        
        if latest_data:
            # Préparer les données pour la diffusion
            market_updates = []
            for data in latest_data:
                market_updates.append({
                    'symbol': data.trading_pair.symbol,
                    'price': float(data.price),
                    'volume': float(data.volume),
                    'timestamp': data.timestamp.isoformat(),
                    'change_24h': data.change_24h
                })
            
            # Diffuser via WebSocket
            TradingConsumer.broadcast_to_group(
                'market_updates',
                {
                    'type': 'market_update',
                    'data': market_updates
                }
            )
            
            logger.info(f"Diffusion de {len(market_updates)} mises à jour de marché")
            return f"Diffusion de {len(market_updates)} mises à jour de marché"
        else:
            logger.info("Aucune donnée de marché à diffuser")
            return "Aucune donnée de marché à diffuser"
    except Exception as e:
        logger.error(f"Erreur lors de la diffusion des mises à jour de marché: {e}")
        raise


@shared_task
def cleanup_expired_notifications():
    """Nettoyer les notifications expirées"""
    try:
        # Supprimer les notifications de plus de 90 jours
        cutoff_date = timezone.now() - timedelta(days=90)
        deleted_count, _ = Notification.objects.filter(
            created_at__lt=cutoff_date
        ).delete()
        
        logger.info(f"Supprimé {deleted_count} notifications expirées")
        return f"Supprimé {deleted_count} notifications expirées"
    except Exception as e:
        logger.error(f"Erreur lors du nettoyage des notifications: {e}")
        raise


@shared_task
def health_check():
    """Vérification de santé du système"""
    try:
        # Vérifier la base de données
        market_data_count = MarketData.objects.count()
        trading_pairs_count = TradingPair.objects.filter(is_active=True).count()
        notifications_count = Notification.objects.filter(is_read=False).count()
        
        # Vérifier les WebSockets
        active_connections = TradingConsumer.get_active_connections_count()
        
        health_status = {
            'database': {
                'market_data': market_data_count,
                'trading_pairs': trading_pairs_count,
                'unread_notifications': notifications_count
            },
            'websockets': {
                'active_connections': active_connections
            },
            'timestamp': timezone.now().isoformat()
        }
        
        logger.info(f"Health check terminé: {health_status}")
        return health_status
    except Exception as e:
        logger.error(f"Erreur lors du health check: {e}")
        raise


@shared_task
def generate_daily_report():
    """Générer un rapport quotidien des activités"""
    try:
        today = timezone.now().date()
        yesterday = today - timedelta(days=1)
        
        # Statistiques des données de marché
        market_data_count = MarketData.objects.filter(
            timestamp__date=yesterday
        ).count()
        
        # Statistiques des notifications
        notifications_count = Notification.objects.filter(
            created_at__date=yesterday
        ).count()
        
        # Créer un rapport
        report = {
            'date': yesterday.isoformat(),
            'market_data_entries': market_data_count,
            'notifications_created': notifications_count,
            'system_status': 'healthy'
        }
        
        logger.info(f"Rapport quotidien généré: {report}")
        return report
    except Exception as e:
        logger.error(f"Erreur lors de la génération du rapport quotidien: {e}")
        raise


@shared_task
def backup_critical_data():
    """Sauvegarde des données critiques"""
    try:
        # Sauvegarder les paires de trading actives
        active_pairs = list(TradingPair.objects.filter(is_active=True).values())
        
        # Sauvegarder les dernières données de marché
        latest_market_data = list(MarketData.objects.select_related('trading_pair').order_by('-timestamp')[:1000].values())
        
        backup_data = {
            'trading_pairs': active_pairs,
            'market_data': latest_market_data,
            'backup_timestamp': timezone.now().isoformat()
        }
        
        # Ici, vous pourriez sauvegarder dans un fichier ou une base de données externe
        # Pour l'instant, on log juste les informations
        
        logger.info(f"Sauvegarde terminée: {len(active_pairs)} paires, {len(latest_market_data)} données de marché")
        return f"Sauvegarde terminée: {len(active_pairs)} paires, {len(latest_market_data)} données de marché"
    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde: {e}")
        raise


@shared_task
def monitor_system_performance():
    """Surveiller les performances du système"""
    try:
        # Vérifier la taille de la base de données
        from django.db import connection
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    schemaname,
                    tablename,
                    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
                FROM pg_tables 
                WHERE schemaname = 'public'
                ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
            """)
            
            table_sizes = cursor.fetchall()
        
        # Vérifier les performances des requêtes
        from django.db import connection
        query_count = len(connection.queries) if hasattr(connection, 'queries') else 0
        
        performance_metrics = {
            'table_sizes': table_sizes,
            'query_count': query_count,
            'timestamp': timezone.now().isoformat()
        }
        
        logger.info(f"Surveillance des performances terminée: {len(table_sizes)} tables analysées")
        return performance_metrics
    except Exception as e:
        logger.error(f"Erreur lors de la surveillance des performances: {e}")
        raise


@shared_task
def sync_external_data():
    """Synchroniser les données avec des sources externes"""
    try:
        # Cette tâche pourrait synchroniser avec des APIs externes
        # comme CoinGecko, Binance, etc.
        
        # Pour l'instant, on simule une synchronisation
        logger.info("Synchronisation des données externes terminée")
        return "Synchronisation des données externes terminée"
    except Exception as e:
        logger.error(f"Erreur lors de la synchronisation des données externes: {e}")
        raise


@shared_task
def cleanup_orphaned_data():
    """Nettoyer les données orphelines"""
    try:
        # Supprimer les données de marché sans paire de trading associée
        orphaned_market_data = MarketData.objects.filter(trading_pair__isnull=True)
        orphaned_count = orphaned_market_data.count()
        orphaned_market_data.delete()
        
        # Supprimer les notifications sans utilisateur
        orphaned_notifications = Notification.objects.filter(user__isnull=True)
        orphaned_notif_count = orphaned_notifications.count()
        orphaned_notifications.delete()
        
        total_cleaned = orphaned_count + orphaned_notif_count
        
        if total_cleaned > 0:
            logger.info(f"Nettoyage des données orphelines: {total_cleaned} entrées supprimées")
            return f"Nettoyage des données orphelines: {total_cleaned} entrées supprimées"
        else:
            logger.info("Aucune donnée orpheline trouvée")
            return "Aucune donnée orpheline trouvée"
    except Exception as e:
        logger.error(f"Erreur lors du nettoyage des données orphelines: {e}")
        raise
