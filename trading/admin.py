from django.contrib import admin
from .models import Trade, Position, TradingSession, RiskManagement


@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = ('user', 'symbol', 'trade_type', 'quantity', 'entry_price', 'profit', 'is_open', 'status', 'created_at')
    list_filter = ('trade_type', 'status', 'is_open', 'symbol', 'created_at')
    search_fields = ('user__username', 'symbol', 'notes')
    readonly_fields = ('created_at', 'updated_at', 'closed_at', 'profit', 'profit_percentage')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('user', 'symbol', 'trade_type', 'quantity', 'entry_price')
        }),
        ('Gestion des risques', {
            'fields': ('stop_loss', 'take_profit')
        }),
        ('Statut et résultats', {
            'fields': ('is_open', 'status', 'exit_price', 'profit', 'profit_percentage')
        }),
        ('Métadonnées', {
            'fields': ('ai_signal_confidence', 'ai_signal_type', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'closed_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['close_trades', 'calculate_profits']
    
    def close_trades(self, request, queryset):
        updated = 0
        for trade in queryset.filter(is_open=True):
            if trade.exit_price:
                trade.close_trade(trade.exit_price)
                updated += 1
        self.message_user(request, f'{updated} trade(s) fermé(s).')
    close_trades.short_description = "Fermer les trades sélectionnés"
    
    def calculate_profits(self, request, queryset):
        updated = 0
        for trade in queryset:
            if trade.is_open and trade.exit_price:
                trade.calculate_profit(trade.exit_price)
                updated += 1
        self.message_user(request, f'{updated} profit(s) calculé(s).')
    calculate_profits.short_description = "Recalculer les profits"


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('user', 'symbol', 'side', 'quantity', 'average_price', 'unrealized_pnl', 'unrealized_pnl_percentage')
    list_filter = ('side', 'symbol', 'created_at')
    search_fields = ('user__username', 'symbol')
    readonly_fields = ('unrealized_pnl', 'unrealized_pnl_percentage', 'created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('user', 'symbol', 'side', 'quantity', 'average_price')
        }),
        ('Gestion des risques', {
            'fields': ('stop_loss', 'take_profit')
        }),
        ('PnL', {
            'fields': ('unrealized_pnl', 'unrealized_pnl_percentage')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TradingSession)
class TradingSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'start_time', 'end_time', 'initial_balance', 'final_balance', 'session_profit', 'trades_count', 'winning_trades')
    list_filter = ('start_time', 'end_time')
    search_fields = ('user__username',)
    readonly_fields = ('start_time', 'session_profit', 'trades_count', 'winning_trades')
    ordering = ('-start_time',)
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('user', 'start_time', 'end_time')
        }),
        ('Balances', {
            'fields': ('initial_balance', 'final_balance', 'session_profit')
        }),
        ('Statistiques', {
            'fields': ('trades_count', 'winning_trades')
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('user')


@admin.register(RiskManagement)
class RiskManagementAdmin(admin.ModelAdmin):
    list_display = ('user', 'max_position_size', 'max_daily_loss', 'max_drawdown', 'use_stop_loss', 'use_take_profit')
    list_filter = ('use_stop_loss', 'use_take_profit')
    search_fields = ('user__username',)
    ordering = ('user__username',)
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Limites de position', {
            'fields': ('max_position_size', 'max_daily_loss', 'max_drawdown')
        }),
        ('Gestion des risques', {
            'fields': ('use_stop_loss', 'use_take_profit', 'default_stop_loss_percentage', 'default_take_profit_percentage')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
