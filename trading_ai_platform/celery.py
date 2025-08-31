"""
Celery configuration for trading_ai_platform project.
"""

import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trading_ai_platform.settings')

app = Celery('trading_ai_platform')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

# Configuration Celery Beat
from celery.schedules import crontab

app.conf.beat_schedule = {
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
    'health-check': {
        'task': 'core.tasks.health_check',
        'schedule': crontab(minute='*/30'),  # Toutes les 30 minutes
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
    
    # Tâches d'IA
    'generate-ai-signals': {
        'task': 'ai_engine.tasks.generate_ai_signals',
        'schedule': crontab(minute='*/5'),  # Toutes les 5 minutes
    },
    'validate-ai-signals': {
        'task': 'ai_engine.tasks.validate_ai_signals',
        'schedule': crontab(minute='*/2'),  # Toutes les 2 minutes
    },
    
    # Tâches en temps réel
    'broadcast-market-update': {
        'task': 'core.tasks.broadcast_market_update',
        'schedule': crontab(minute='*/1'),  # Toutes les minutes
    },
}
