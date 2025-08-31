from celery.schedules import crontab
from django.conf import settings

# Configuration des tâches planifiées
CELERY_BEAT_SCHEDULE = {
    # Tâches quotidiennes
    'cleanup-old-market-data': {
        'task': 'core.tasks.cleanup_old_market_data',
        'schedule': crontab(hour=2, minute=0),  # Tous les jours à 2h00
    },
    'update-trading-pairs-status': {
        'task': 'core.tasks.update_trading_pairs_status',
        'schedule': crontab(hour=3, minute=0),  # Tous les jours à 3h00
    },
    'send-system-notifications': {
        'task': 'core.tasks.send_system_notifications',
        'schedule': crontab(hour=9, minute=0),  # Tous les jours à 9h00
    },
    'cleanup-expired-notifications': {
        'task': 'core.tasks.cleanup_expired_notifications',
        'schedule': crontab(hour=4, minute=0),  # Tous les jours à 4h00
    },
    'health-check': {
        'task': 'core.tasks.health_check',
        'schedule': crontab(minute='*/30'),  # Toutes les 30 minutes
    },
    'generate-daily-report': {
        'task': 'core.tasks.generate_daily_report',
        'schedule': crontab(hour=1, minute=0),  # Tous les jours à 1h00
    },
    'backup-critical-data': {
        'task': 'core.tasks.backup_critical_data',
        'schedule': crontab(hour=5, minute=0),  # Tous les jours à 5h00
    },
    'monitor-system-performance': {
        'task': 'core.tasks.monitor_system_performance',
        'schedule': crontab(hour='*/2'),  # Toutes les 2 heures
    },
    'sync-external-data': {
        'task': 'core.tasks.sync_external_data',
        'schedule': crontab(minute='*/15'),  # Toutes les 15 minutes
    },
    'cleanup-orphaned-data': {
        'task': 'core.tasks.cleanup_orphaned_data',
        'schedule': crontab(hour=6, minute=0),  # Tous les jours à 6h00
    },
    
    # Tâches de trading
    'close-expired-positions': {
        'task': 'trading.tasks.close_expired_positions',
        'schedule': crontab(minute='*/5'),  # Toutes les 5 minutes
    },
    'update-position-pnl': {
        'task': 'trading.tasks.update_position_pnl',
        'schedule': crontab(minute='*/1'),  # Toutes les minutes
    },
    'check-risk-limits': {
        'task': 'trading.tasks.check_risk_limits',
        'schedule': crontab(minute='*/10'),  # Toutes les 10 minutes
    },
    'generate-trading-reports': {
        'task': 'trading.tasks.generate_trading_reports',
        'schedule': crontab(hour=0, minute=0),  # Tous les jours à minuit
    },
    'cleanup-old-trades': {
        'task': 'trading.tasks.cleanup_old_trades',
        'schedule': crontab(hour=7, minute=0),  # Tous les jours à 7h00
    },
    'update-trading-sessions': {
        'task': 'trading.tasks.update_trading_sessions',
        'schedule': crontab(hour='*/1'),  # Toutes les heures
    },
    'calculate-performance-metrics': {
        'task': 'trading.tasks.calculate_performance_metrics',
        'schedule': crontab(hour=8, minute=0),  # Tous les jours à 8h00
    },
    'sync-external-trading-data': {
        'task': 'trading.tasks.sync_external_trading_data',
        'schedule': crontab(minute='*/2'),  # Toutes les 2 minutes
    },
    'backup-trading-data': {
        'task': 'trading.tasks.backup_trading_data',
        'schedule': crontab(hour=10, minute=0),  # Tous les jours à 10h00
    },
    
    # Tâches d'IA
    'generate-ai-signals': {
        'task': 'ai_engine.tasks.generate_ai_signals',
        'schedule': crontab(minute='*/5'),  # Toutes les 5 minutes
    },
    'validate-ai-signals': {
        'task': 'ai_engine.tasks.validate_ai_signals',
        'schedule': crontab(minute='*/2'),  # Toutes les 2 minutes
    },
    'analyze-market-conditions': {
        'task': 'ai_engine.tasks.analyze_market_conditions',
        'schedule': crontab(minute='*/10'),  # Toutes les 10 minutes
    },
    'evaluate-model-performance': {
        'task': 'ai_engine.tasks.evaluate_model_performance',
        'schedule': crontab(hour=12, minute=0),  # Tous les jours à 12h00
    },
    'cleanup-expired-signals': {
        'task': 'ai_engine.tasks.cleanup_expired_signals',
        'schedule': crontab(hour=11, minute=0),  # Tous les jours à 11h00
    },
    'retrain-underperforming-models': {
        'task': 'ai_engine.tasks.retrain_underperforming_models',
        'schedule': crontab(hour=14, minute=0),  # Tous les jours à 14h00
    },
    'backup-ai-models': {
        'task': 'ai_engine.tasks.backup_ai_models',
        'schedule': crontab(hour=16, minute=0),  # Tous les jours à 16h00
    },
    
    # Tâches en temps réel
    'broadcast-market-update': {
        'task': 'core.tasks.broadcast_market_update',
        'schedule': crontab(minute='*/1'),  # Toutes les minutes
    },
}

# Configuration des tâches périodiques
CELERY_BEAT_SCHEDULE_FLEXIBLE = {
    # Tâches qui peuvent être exécutées en parallèle
    'parallel-tasks': {
        'cleanup-old-market-data': {'schedule': 86400},  # 24 heures
        'update-trading-pairs-status': {'schedule': 86400},  # 24 heures
        'cleanup-expired-notifications': {'schedule': 86400},  # 24 heures
        'generate-daily-report': {'schedule': 86400},  # 24 heures
        'backup-critical-data': {'schedule': 86400},  # 24 heures
        'cleanup-orphaned-data': {'schedule': 86400},  # 24 heures
        'cleanup-old-trades': {'schedule': 86400},  # 24 heures
        'generate-trading-reports': {'schedule': 86400},  # 24 heures
        'calculate-performance-metrics': {'schedule': 86400},  # 24 heures
        'backup-trading-data': {'schedule': 86400},  # 24 heures
        'evaluate-model-performance': {'schedule': 86400},  # 24 heures
        'cleanup-expired-signals': {'schedule': 86400},  # 24 heures
        'retrain-underperforming-models': {'schedule': 86400},  # 24 heures
        'backup-ai-models': {'schedule': 86400},  # 24 heures
    },
    
    # Tâches critiques (exécution immédiate en cas d'échec)
    'critical-tasks': {
        'health-check': {'schedule': 1800, 'retry': True, 'max_retries': 3},  # 30 minutes
        'check-risk-limits': {'schedule': 600, 'retry': True, 'max_retries': 5},  # 10 minutes
        'close-expired-positions': {'schedule': 300, 'retry': True, 'max_retries': 3},  # 5 minutes
        'update-position-pnl': {'schedule': 60, 'retry': True, 'max_retries': 3},  # 1 minute
    },
    
    # Tâches de surveillance (exécution régulière)
    'monitoring-tasks': {
        'monitor-system-performance': {'schedule': 7200},  # 2 heures
        'sync-external-data': {'schedule': 900},  # 15 minutes
        'sync-external-trading-data': {'schedule': 120},  # 2 minutes
        'broadcast-market-update': {'schedule': 60},  # 1 minute
    },
    
    # Tâches d'IA (exécution selon la charge)
    'ai-tasks': {
        'generate-ai-signals': {'schedule': 300, 'adaptive': True},  # 5 minutes, adaptatif
        'validate-ai-signals': {'schedule': 120, 'adaptive': True},  # 2 minutes, adaptatif
        'analyze-market-conditions': {'schedule': 600, 'adaptive': True},  # 10 minutes, adaptatif
    },
}

# Configuration des tâches d'urgence
EMERGENCY_TASKS = {
    'system-overload': [
        'core.tasks.health_check',
        'core.tasks.monitor_system_performance',
    ],
    'market-crash': [
        'trading.tasks.check_risk_limits',
        'trading.tasks.close_expired_positions',
        'ai_engine.tasks.generate_ai_signals',
    ],
    'ai-model-failure': [
        'ai_engine.tasks.evaluate_model_performance',
        'ai_engine.tasks.retrain_underperforming_models',
    ],
}

# Configuration des tâches de maintenance
MAINTENANCE_TASKS = {
    'daily': [
        'core.tasks.cleanup_old_market_data',
        'core.tasks.update_trading_pairs_status',
        'core.tasks.send_system_notifications',
        'core.tasks.generate_daily_report',
        'core.tasks.backup_critical_data',
        'trading.tasks.generate_trading_reports',
        'trading.tasks.calculate_performance_metrics',
        'trading.tasks.backup_trading_data',
        'ai_engine.tasks.evaluate_model_performance',
        'ai_engine.tasks.backup_ai_models',
    ],
    'weekly': [
        'core.tasks.cleanup_orphaned_data',
        'trading.tasks.cleanup_old_trades',
        'ai_engine.tasks.retrain_underperforming_models',
    ],
    'monthly': [
        'core.tasks.monitor_system_performance',
        'ai_engine.tasks.backup_ai_models',
    ],
}
