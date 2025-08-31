from django.contrib import admin
from .models import AIModel, AISignal, MarketAnalysis, PredictionAccuracy


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'model_type', 'version', 'accuracy', 'is_active', 'created_at', 'updated_at')
    list_filter = ('model_type', 'is_active', 'created_at')
    search_fields = ('name', 'model_type')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'model_type', 'version')
        }),
        ('Fichiers du modèle', {
            'fields': ('file_path',)
        }),
        ('Performance', {
            'fields': ('accuracy', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_model', 'deactivate_model']
    
    def activate_model(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} modèle(s) activé(s).')
    activate_model.short_description = "Activer les modèles sélectionnés"
    
    def deactivate_model(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} modèle(s) désactivé(s).')
    deactivate_model.short_description = "Désactiver les modèles sélectionnés"


@admin.register(AISignal)
class AISignalAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'signal_type', 'confidence', 'confidence_level', 'price_at_signal', 'expires_at', 'created_at')
    list_filter = ('signal_type', 'symbol', 'confidence_level', 'created_at', 'expires_at')
    search_fields = ('symbol', 'ai_model__name')
    readonly_fields = ('created_at', 'expires_at', 'confidence_level')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Signal', {
            'fields': ('symbol', 'signal_type', 'confidence', 'confidence_level', 'price_at_signal', 'expires_at')
        }),
        ('Modèle et validation', {
            'fields': ('ai_model', 'is_validated', 'validation_result', 'actual_price_change')
        }),
        ('Métadonnées', {
            'fields': ('technical_indicators', 'market_conditions', 'prediction_horizon')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['validate_signals', 'invalidate_signals']
    
    def validate_signals(self, request, queryset):
        updated = queryset.update(is_validated=True)
        self.message_user(request, f'{updated} signal(aux) validé(s).')
    validate_signals.short_description = "Valider les signaux sélectionnés"
    
    def invalidate_signals(self, request, queryset):
        updated = queryset.update(is_validated=False)
        self.message_user(request, f'{updated} signal(aux) invalidé(s).')
    invalidate_signals.short_description = "Invalider les signaux sélectionnés"


@admin.register(MarketAnalysis)
class MarketAnalysisAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'timestamp', 'trend_direction', 'ai_sentiment', 'sentiment_score', 'close_price')
    list_filter = ('trend_direction', 'ai_sentiment', 'symbol', 'timestamp')
    search_fields = ('symbol',)
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)
    
    fieldsets = (
        ('Analyse', {
            'fields': ('symbol', 'timestamp')
        }),
        ('Indicateurs techniques', {
            'fields': ('rsi', 'macd', 'macd_signal', 'macd_histogram', 'bollinger_upper', 'bollinger_middle', 'bollinger_lower', 'ema_20', 'ema_50', 'sma_200')
        }),
        ('Données de prix', {
            'fields': ('open_price', 'high_price', 'low_price', 'close_price', 'volume')
        }),
        ('Patterns et sentiment', {
            'fields': ('detected_patterns', 'trend_direction', 'ai_sentiment', 'sentiment_score')
        }),
    )


@admin.register(PredictionAccuracy)
class PredictionAccuracyAdmin(admin.ModelAdmin):
    list_display = ('ai_model', 'symbol', 'period_start', 'period_end', 'accuracy_rate', 'total_predictions', 'correct_predictions')
    list_filter = ('ai_model', 'symbol', 'period_start')
    search_fields = ('ai_model__name', 'symbol')
    readonly_fields = ('created_at',)
    ordering = ('-period_start',)
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('ai_model', 'symbol', 'period_start', 'period_end')
        }),
        ('Métriques de précision', {
            'fields': ('total_predictions', 'correct_predictions', 'accuracy_rate')
        }),
        ('Métriques détaillées', {
            'fields': ('buy_accuracy', 'sell_accuracy', 'hold_accuracy')
        }),
        ('Performance financière', {
            'fields': ('total_return', 'sharpe_ratio', 'max_drawdown')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['recalculate_accuracy']
    
    def recalculate_accuracy(self, request, queryset):
        for obj in queryset:
            obj.calculate_accuracy()
        self.message_user(request, f'Précision recalculée pour {queryset.count()} objet(s).')
    recalculate_accuracy.short_description = "Recalculer la précision"
