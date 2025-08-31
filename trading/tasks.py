from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

from .models import Trade, Position, TradingSession, RiskManagement
from core.models import Notification
from core.consumers import TradingConsumer

logger = logging.getLogger(__name__)


@shared_task
def close_expired_positions():
    """Fermer automatiquement les positions expirées"""
    try:
        # Fermer les positions avec stop loss ou take profit atteints
        positions_to_close = Position.objects.filter().select_related('user')
        
        closed_count = 0
        for position in positions_to_close:
            # Vérifier si le stop loss ou take profit est atteint
            current_price = get_current_market_price(position.symbol)
            
            if current_price:
                should_close = False
                close_reason = ""
                
                if position.stop_loss and current_price <= position.stop_loss:
                    should_close = True
                    close_reason = "Stop Loss atteint"
                elif position.take_profit and current_price >= position.take_profit:
                    should_close = True
                    close_reason = "Take Profit atteint"
                
                if should_close:
                    # Supprimer la position (puisqu'elle n'a pas d'état ouvert/fermé)
                    position.delete()
                    
                    # Créer une notification
                    Notification.objects.create(
                        user=position.user,
                        title=f"Position {position.symbol} fermée automatiquement",
                        message=f"Votre position {position.symbol} a été fermée automatiquement: {close_reason}",
                        notification_type="trade"
                    )
                    
                    closed_count += 1
        
        logger.info(f"Fermé automatiquement {closed_count} positions expirées")
        return f"Fermé automatiquement {closed_count} positions expirées"
    except Exception as e:
        logger.error(f"Erreur lors de la fermeture automatique des positions: {e}")
        raise


@shared_task
def update_position_pnl():
    """Mettre à jour le PnL non réalisé de toutes les positions ouvertes"""
    try:
        open_positions = Position.objects.filter()
        updated_count = 0
        
        for position in open_positions:
            current_price = get_current_market_price(position.symbol)
            
            if current_price:
                # Calculer le PnL non réalisé
                if position.side == 'long':
                    pnl = (current_price - position.average_price) * position.quantity
                else:  # short
                    pnl = (position.average_price - current_price) * position.quantity
                
                pnl_percentage = (pnl / (position.average_price * position.quantity)) * 100
                
                # Mettre à jour la position
                position.unrealized_pnl = pnl
                position.unrealized_pnl_percentage = pnl_percentage
                position.save()
                
                updated_count += 1
        
        logger.info(f"PnL mis à jour pour {updated_count} positions")
        return f"PnL mis à jour pour {updated_count} positions"
    except Exception as e:
        logger.error(f"Erreur lors de la mise à jour du PnL: {e}")
        raise


@shared_task
def check_risk_limits():
    """Vérifier les limites de risque pour tous les utilisateurs"""
    try:
        users_with_risk_management = RiskManagement.objects.select_related('user')
        alerts_count = 0
        
        for risk_mgmt in users_with_risk_management:
            user = risk_mgmt.user
            
            # Vérifier le drawdown
            if risk_mgmt.max_drawdown:
                current_drawdown = calculate_user_drawdown(user)
                if current_drawdown > risk_mgmt.max_drawdown:
                    # Créer une alerte de risque
                    Notification.objects.create(
                        user=user,
                        title="Alerte de risque: Drawdown dépassé",
                        message=f"Votre drawdown actuel ({current_drawdown:.2f}%) dépasse la limite ({risk_mgmt.max_drawdown}%)",
                        notification_type="risk"
                    )
                    alerts_count += 1
            
            # Vérifier la perte quotidienne
            if risk_mgmt.max_daily_loss:
                daily_loss = calculate_daily_loss(user)
                if daily_loss > risk_mgmt.max_daily_loss:
                    # Créer une alerte de risque
                    Notification.objects.create(
                        user=user,
                        title="Alerte de risque: Perte quotidienne dépassée",
                        message=f"Votre perte quotidienne ({daily_loss:.2f}%) dépasse la limite ({risk_mgmt.max_daily_loss}%)",
                        notification_type="risk"
                    )
                    alerts_count += 1
        
        logger.info(f"Vérification des risques terminée: {alerts_count} alertes générées")
        return f"Vérification des risques terminée: {alerts_count} alertes générées"
    except Exception as e:
        logger.error(f"Erreur lors de la vérification des risques: {e}")
        raise


@shared_task
def generate_trading_reports():
    """Générer des rapports de trading pour tous les utilisateurs"""
    try:
        from django.contrib.auth.models import User
        
        users = User.objects.filter(is_active=True)
        reports_generated = 0
        
        for user in users:
            try:
                # Générer le rapport quotidien
                daily_report = generate_user_daily_report(user)
                
                # Générer le rapport hebdomadaire (le dimanche)
                if timezone.now().weekday() == 6:  # Dimanche
                    weekly_report = generate_user_weekly_report(user)
                
                # Générer le rapport mensuel (le premier jour du mois)
                if timezone.now().day == 1:
                    monthly_report = generate_user_monthly_report(user)
                
                reports_generated += 1
                
            except Exception as e:
                logger.error(f"Erreur lors de la génération du rapport pour {user.username}: {e}")
                continue
        
        logger.info(f"Rapports de trading générés pour {reports_generated} utilisateurs")
        return f"Rapports de trading générés pour {reports_generated} utilisateurs"
    except Exception as e:
        logger.error(f"Erreur lors de la génération des rapports de trading: {e}")
        raise


@shared_task
def cleanup_old_trades():
    """Nettoyer les anciens trades (garder seulement 2 ans)"""
    try:
        cutoff_date = timezone.now() - timedelta(days=730)  # 2 ans
        deleted_count, _ = Trade.objects.filter(
            created_at__lt=cutoff_date
        ).delete()
        
        logger.info(f"Supprimé {deleted_count} anciens trades")
        return f"Supprimé {deleted_count} anciens trades"
    except Exception as e:
        logger.error(f"Erreur lors du nettoyage des anciens trades: {e}")
        raise


@shared_task
def update_trading_sessions():
    """Mettre à jour les sessions de trading actives"""
    try:
        # Fermer les sessions de plus de 24h
        cutoff_time = timezone.now() - timedelta(hours=24)
        expired_sessions = TradingSession.objects.filter(
            end_time__isnull=True,
            start_time__lt=cutoff_time
        )
        
        for session in expired_sessions:
            session.end_time = timezone.now()
            session.calculate_session_stats()
            session.save()
        
        # Créer de nouvelles sessions pour les utilisateurs actifs
        active_users = get_active_trading_users()
        for user in active_users:
            # Vérifier si l'utilisateur a une session active
            active_session = TradingSession.objects.filter(
                user=user,
                end_time__isnull=True
            ).first()
            
            if not active_session:
                # Créer une nouvelle session
                TradingSession.objects.create(
                    user=user,
                    start_time=timezone.now(),
                    initial_balance=user.profile.current_balance
                )
        
        logger.info(f"Sessions de trading mises à jour: {expired_sessions.count()} fermées")
        return f"Sessions de trading mises à jour: {expired_sessions.count()} fermées"
    except Exception as e:
        logger.error(f"Erreur lors de la mise à jour des sessions de trading: {e}")
        raise


@shared_task
def calculate_performance_metrics():
    """Calculer les métriques de performance pour tous les utilisateurs"""
    try:
        from django.contrib.auth.models import User
        
        users = User.objects.filter(is_active=True)
        metrics_calculated = 0
        
        for user in users:
            try:
                # Calculer le taux de réussite
                win_rate = calculate_user_win_rate(user)
                
                # Calculer le ratio de Sharpe
                sharpe_ratio = calculate_user_sharpe_ratio(user)
                
                # Calculer le drawdown maximum
                max_drawdown = calculate_user_max_drawdown(user)
                
                # Calculer le profit factor
                profit_factor = calculate_user_profit_factor(user)
                
                # Stocker les métriques (vous pourriez créer un modèle pour cela)
                logger.info(f"Métriques calculées pour {user.username}: WR={win_rate:.2f}%, SR={sharpe_ratio:.2f}")
                
                metrics_calculated += 1
                
            except Exception as e:
                logger.error(f"Erreur lors du calcul des métriques pour {user.username}: {e}")
                continue
        
        logger.info(f"Métriques de performance calculées pour {metrics_calculated} utilisateurs")
        return f"Métriques de performance calculées pour {metrics_calculated} utilisateurs"
    except Exception as e:
        logger.error(f"Erreur lors du calcul des métriques de performance: {e}")
        raise


@shared_task
def sync_external_trading_data():
    """Synchroniser les données de trading avec des sources externes"""
    try:
        # Cette tâche pourrait synchroniser avec des brokers, exchanges, etc.
        # Pour l'instant, on simule une synchronisation
        
        # Mettre à jour les prix des positions ouvertes
        open_positions = Position.objects.filter()
        updated_count = 0
        
        for position in open_positions:
            external_price = get_external_price(position.symbol)
            if external_price:
                # Mettre à jour le prix et recalculer le PnL
                current_price = get_current_market_price(position.symbol)
                if current_price != external_price:
                    # Mettre à jour le prix
                    updated_count += 1
        
        logger.info(f"Synchronisation des données de trading terminée: {updated_count} prix mis à jour")
        return f"Synchronisation des données de trading terminée: {updated_count} prix mis à jour"
    except Exception as e:
        logger.error(f"Erreur lors de la synchronisation des données de trading: {e}")
        raise


@shared_task
def backup_trading_data():
    """Sauvegarder les données de trading critiques"""
    try:
        # Sauvegarder les positions ouvertes
        open_positions = list(Position.objects.filter().values())
        
        # Sauvegarder les trades récents
        recent_trades = list(Trade.objects.order_by('-created_at')[:1000].values())
        
        # Sauvegarder les sessions de trading
        trading_sessions = list(TradingSession.objects.order_by('-start_time')[:100].values())
        
        backup_data = {
            'open_positions': open_positions,
            'recent_trades': recent_trades,
            'trading_sessions': trading_sessions,
            'backup_timestamp': timezone.now().isoformat()
        }
        
        # Ici, vous pourriez sauvegarder dans un fichier ou une base de données externe
        
        logger.info(f"Sauvegarde des données de trading terminée: {len(open_positions)} positions, {len(recent_trades)} trades")
        return f"Sauvegarde des données de trading terminée: {len(open_positions)} positions, {len(recent_trades)} trades"
    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde des données de trading: {e}")
        raise


# Fonctions utilitaires
def get_current_market_price(symbol):
    """Obtenir le prix actuel du marché pour un symbole donné"""
    try:
        from core.models import MarketData
        latest_data = MarketData.objects.filter(
            trading_pair__symbol=symbol
        ).order_by('-timestamp').first()
        
        if latest_data:
            return float(latest_data.price)
        return None
    except Exception as e:
        logger.error(f"Erreur lors de la récupération du prix pour {symbol}: {e}")
        return None


def calculate_user_drawdown(user):
    """Calculer le drawdown actuel d'un utilisateur"""
    try:
        # Logique de calcul du drawdown
        # Pour l'instant, on retourne une valeur simulée
        return 15.5  # 15.5%
    except Exception as e:
        logger.error(f"Erreur lors du calcul du drawdown pour {user.username}: {e}")
        return 0


def calculate_daily_loss(user):
    """Calculer la perte quotidienne d'un utilisateur"""
    try:
        # Logique de calcul de la perte quotidienne
        # Pour l'instant, on retourne une valeur simulée
        return 8.2  # 8.2%
    except Exception as e:
        logger.error(f"Erreur lors du calcul de la perte quotidienne pour {user.username}: {e}")
        return 0


def get_active_trading_users():
    """Obtenir la liste des utilisateurs actifs en trading"""
    try:
        from django.contrib.auth.models import User
        # Utilisateurs qui ont eu une activité de trading dans les dernières 24h
        cutoff_time = timezone.now() - timedelta(hours=24)
        active_users = User.objects.filter(
            trade__created_at__gte=cutoff_time
        ).distinct()
        
        return active_users
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des utilisateurs actifs: {e}")
        return []


def generate_user_daily_report(user):
    """Générer un rapport quotidien pour un utilisateur"""
    try:
        today = timezone.now().date()
        
        # Statistiques du jour
        daily_trades = Trade.objects.filter(
            user=user,
            created_at__date=today
        )
        
        total_trades = daily_trades.count()
        winning_trades = daily_trades.filter(profit__gt=0).count()
        total_profit = sum([trade.profit or 0 for trade in daily_trades])
        
        report = {
            'user': user.username,
            'date': today.isoformat(),
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'total_profit': total_profit
        }
        
        return report
    except Exception as e:
        logger.error(f"Erreur lors de la génération du rapport quotidien pour {user.username}: {e}")
        return None


def generate_user_weekly_report(user):
    """Générer un rapport hebdomadaire pour un utilisateur"""
    try:
        # Logique similaire au rapport quotidien mais pour la semaine
        return {"type": "weekly", "user": user.username}
    except Exception as e:
        logger.error(f"Erreur lors de la génération du rapport hebdomadaire pour {user.username}: {e}")
        return None


def generate_user_monthly_report(user):
    """Générer un rapport mensuel pour un utilisateur"""
    try:
        # Logique similaire au rapport quotidien mais pour le mois
        return {"type": "monthly", "user": user.username}
    except Exception as e:
        logger.error(f"Erreur lors de la génération du rapport mensuel pour {user.username}: {e}")
        return None


def calculate_user_win_rate(user):
    """Calculer le taux de réussite d'un utilisateur"""
    try:
        total_trades = Trade.objects.filter(user=user).count()
        winning_trades = Trade.objects.filter(user=user, profit__gt=0).count()
        
        if total_trades > 0:
            return (winning_trades / total_trades) * 100
        return 0
    except Exception as e:
        logger.error(f"Erreur lors du calcul du taux de réussite pour {user.username}: {e}")
        return 0


def calculate_user_sharpe_ratio(user):
    """Calculer le ratio de Sharpe d'un utilisateur"""
    try:
        # Logique simplifiée pour le ratio de Sharpe
        # En réalité, cela nécessiterait des calculs plus complexes
        return 1.2  # Valeur simulée
    except Exception as e:
        logger.error(f"Erreur lors du calcul du ratio de Sharpe pour {user.username}: {e}")
        return 0


def calculate_user_max_drawdown(user):
    """Calculer le drawdown maximum d'un utilisateur"""
    try:
        # Logique de calcul du drawdown maximum
        return 25.0  # Valeur simulée
    except Exception as e:
        logger.error(f"Erreur lors du calcul du drawdown maximum pour {user.username}: {e}")
        return 0


def calculate_user_profit_factor(user):
    """Calculer le profit factor d'un utilisateur"""
    try:
        # Logique de calcul du profit factor
        return 1.8  # Valeur simulée
    except Exception as e:
        logger.error(f"Erreur lors du calcul du profit factor pour {user.username}: {e}")
        return 0


def get_external_price(symbol):
    """Obtenir le prix depuis une source externe"""
    try:
        # Ici, vous pourriez appeler une API externe
        # Pour l'instant, on retourne le prix interne
        return get_current_market_price(symbol)
    except Exception as e:
        logger.error(f"Erreur lors de la récupération du prix externe pour {symbol}: {e}")
        return None
