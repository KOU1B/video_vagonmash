from django.contrib import admin
from .models import Video, ClientPC, ClientGroup, ScheduleEntry, Playlist, Settings, EmergencyMessage

@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('name', 'uploaded_at')
    search_fields = ('name',)

@admin.register(ClientPC)
class ClientPCAdmin(admin.ModelAdmin):
    list_display = ('name', 'group', 'is_online', 'last_heartbeat', 'ip_address')
    list_filter = ('is_online', 'group')
    search_fields = ('name', 'ip_address')
    readonly_fields = ('last_heartbeat', 'is_online', 'ip_address', 'auth_token')
    actions = ['assign_to_group']

    def assign_to_group(self, request, queryset):
        # This is a placeholder for a future action to bulk-assign clients to a group.
        # For now, it does nothing. A proper implementation would involve an intermediate page.
        pass
    assign_to_group.short_description = "Assign selected clients to a group"


@admin.register(ClientGroup)
class ClientGroupAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    filter_horizontal = ('videos',)

@admin.register(ScheduleEntry)
class ScheduleEntryAdmin(admin.ModelAdmin):
    list_display = ('playlist', 'group', 'start_time', 'end_time')
    list_filter = ('group',)
    search_fields = ('playlist__name', 'group__name')

@admin.register(Settings)
class SettingsAdmin(admin.ModelAdmin):
    list_display = ('client_offline_timeout', 'telegram_chat_id')

@admin.register(EmergencyMessage)
class EmergencyMessageAdmin(admin.ModelAdmin):
    list_display = ('playlist', 'duration', 'timestamp', 'is_active')
    list_filter = ('is_active',)
    readonly_fields = ('timestamp',)
