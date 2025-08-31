"""
Configuration d'administration personnalisée pour Jazzmin
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

# Configuration personnalisée de l'admin
admin.site.site_header = "Trading AI Platform - Administration"
admin.site.site_title = "Trading AI Admin"
admin.site.index_title = "Tableau de bord de la plateforme Trading AI"

# Personnalisation de l'admin User
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined', 'last_login')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Dates importantes', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )

# Remplacer l'admin User par défaut
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Configuration des modèles d'administration
@admin.register(User)
class UserAdmin(CustomUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined', 'last_login')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('-date_joined',)
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile')
    
    def profile_link(self, obj):
        if hasattr(obj, 'profile'):
            url = reverse('admin:users_userprofile_change', args=[obj.profile.id])
            return format_html('<a href="{}">Voir le profil</a>', url)
        return "Aucun profil"
    profile_link.short_description = "Profil utilisateur"
    profile_link.allow_tags = True

# Configuration des groupes
@admin.register(admin.models.Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'user_count')
    search_fields = ('name',)
    
    def user_count(self, obj):
        return obj.user_set.count()
    user_count.short_description = "Nombre d'utilisateurs"

# Configuration des sessions
@admin.register(admin.models.LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display = ('action_time', 'user', 'content_type', 'object_repr', 'action_flag', 'change_message')
    list_filter = ('action_flag', 'action_time')
    search_fields = ('object_repr', 'change_message')
    readonly_fields = ('action_time', 'user', 'content_type', 'object_id', 'object_repr', 'action_flag', 'change_message')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False

# Configuration des permissions
@admin.register(admin.models.Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'content_type', 'codename')
    list_filter = ('content_type',)
    search_fields = ('name', 'codename')
    ordering = ('content_type__app_label', 'content_type__model', 'codename')

# Personnalisation de l'index admin
class AdminSite(admin.AdminSite):
    def index(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context.update({
            'title': 'Tableau de bord Trading AI',
            'subtitle': 'Gestion de la plateforme de trading intelligente',
            'welcome_message': 'Bienvenue dans l\'administration de la plateforme Trading AI',
        })
        return super().index(request, extra_context)

# Configuration des actions d'administration
def make_active(modeladmin, request, queryset):
    queryset.update(is_active=True)
make_active.short_description = "Activer les utilisateurs sélectionnés"

def make_inactive(modeladmin, request, queryset):
    queryset.update(is_active=False)
make_inactive.short_description = "Désactiver les utilisateurs sélectionnés"

UserAdmin.actions = [make_active, make_inactive] + list(UserAdmin.actions)
