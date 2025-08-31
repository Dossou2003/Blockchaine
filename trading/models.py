from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal


class Trade(models.Model):
    """Modèle pour les trades utilisateur"""
    TRADE_TYPES = [
        ('buy', 'Acheter'),
        ('sell', 'Vendre'),
    ]
    
    TRADE_STATUS = [
        ('open', 'Ouvert'),
        ('closed', 'Fermé'),
        ('cancelled', 'Annulé'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trades')
    symbol = models.CharField(max_length=20, db_index=True)
    trade_type = models.CharField(max_length=4, choices=TRADE_TYPES)
    quantity = models.DecimalField(max_digits=20, decimal_places=8, validators=[MinValueValidator(Decimal('0.00000001'))])
    entry_price = models.DecimalField(max_digits=20, decimal_places=8)
    exit_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    profit = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    profit_percentage = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    is_open = models.BooleanField(default=True)
    status = models.CharField(max_length=10, choices=TRADE_STATUS, default='open')
    
    # Gestion des risques
    stop_loss = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    take_profit = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    
    # Métadonnées
    ai_signal_confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    ai_signal_type = models.CharField(max_length=10, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['symbol', 'created_at']),
            models.Index(fields=['is_open', 'user']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.symbol} {self.trade_type} @ {self.entry_price}"
    
    def calculate_profit(self, current_price=None):
        """Calculer le profit actuel ou final"""
        if not self.is_open:
            if self.exit_price:
                if self.trade_type == 'buy':
                    profit = (self.exit_price - self.entry_price) * self.quantity
                else:  # sell
                    profit = (self.entry_price - self.exit_price) * self.quantity
                
                self.profit = profit
                self.profit_percentage = (profit / (self.entry_price * self.quantity)) * 100
                self.save()
                return profit
        else:
            if current_price:
                if self.trade_type == 'buy':
                    profit = (current_price - self.entry_price) * self.quantity
                else:  # sell
                    profit = (self.entry_price - current_price) * self.quantity
                
                return profit
        
        return self.profit
    
    def close_trade(self, exit_price):
        """Fermer le trade"""
        self.exit_price = exit_price
        self.is_open = False
        self.status = 'closed'
        self.closed_at = timezone.now()
        self.calculate_profit(exit_price)
        self.save()
    
    @property
    def duration(self):
        """Durée du trade"""
        if self.closed_at:
            return self.closed_at - self.created_at
        return timezone.now() - self.created_at


class Position(models.Model):
    """Modèle pour les positions ouvertes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='positions')
    symbol = models.CharField(max_length=20, db_index=True)
    side = models.CharField(max_length=5, choices=[('long', 'Long'), ('short', 'Short')])
    quantity = models.DecimalField(max_digits=20, decimal_places=8)
    average_price = models.DecimalField(max_digits=20, decimal_places=8)
    unrealized_pnl = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    unrealized_pnl_percentage = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    
    # Gestion des risques
    stop_loss = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    take_profit = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'symbol', 'side']
        indexes = [
            models.Index(fields=['user', 'symbol']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.symbol} {self.side} {self.quantity}"
    
    def update_pnl(self, current_price):
        """Mettre à jour le PnL non réalisé"""
        if self.side == 'long':
            self.unrealized_pnl = (current_price - self.average_price) * self.quantity
        else:  # short
            self.unrealized_pnl = (self.average_price - current_price) * self.quantity
        
        self.unrealized_pnl_percentage = (self.unrealized_pnl / (self.average_price * self.quantity)) * 100
        self.save()


class TradingSession(models.Model):
    """Modèle pour les sessions de trading"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trading_sessions')
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    initial_balance = models.DecimalField(max_digits=20, decimal_places=8)
    final_balance = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    session_profit = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    trades_count = models.IntegerField(default=0)
    winning_trades = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-start_time']
    
    def __str__(self):
        return f"Session {self.user.username} - {self.start_time.date()}"
    
    def end_session(self, final_balance):
        """Terminer la session de trading"""
        self.end_time = timezone.now()
        self.final_balance = final_balance
        self.session_profit = final_balance - self.initial_balance
        self.save()
    
    @property
    def win_rate(self):
        """Taux de réussite de la session"""
        if self.trades_count > 0:
            return (self.winning_trades / self.trades_count) * 100
        return 0


class RiskManagement(models.Model):
    """Modèle pour la gestion des risques"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='risk_settings')
    max_position_size = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)  # % du capital
    max_daily_loss = models.DecimalField(max_digits=5, decimal_places=2, default=2.00)  # % du capital
    max_drawdown = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)  # % du capital
    use_stop_loss = models.BooleanField(default=True)
    use_take_profit = models.BooleanField(default=True)
    default_stop_loss_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=2.00)
    default_take_profit_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=6.00)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user']
    
    def __str__(self):
        return f"Gestion des risques - {self.user.username}"
