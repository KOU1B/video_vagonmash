from django.db import models
from django.contrib.auth.models import User

class Video(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='videos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ClientGroup(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class ClientPC(models.Model):
    name = models.CharField(max_length=255)
    group = models.ForeignKey(ClientGroup, on_delete=models.SET_NULL, null=True, blank=True)
    last_heartbeat = models.DateTimeField(auto_now_add=True)
    is_online = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    # A unique token for each client to authenticate with the server
    auth_token = models.CharField(max_length=255, unique=True, blank=True, null=True)


    def __str__(self):
        return self.name

class Playlist(models.Model):
    name = models.CharField(max_length=255)
    videos = models.ManyToManyField(Video)

    def __str__(self):
        return self.name

class ScheduleEntry(models.Model):
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    group = models.ForeignKey(ClientGroup, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    def __str__(self):
        return f"{self.playlist.name} for {self.group.name} from {self.start_time} to {self.end_time}"

class Settings(models.Model):
    telegram_bot_token = models.CharField(max_length=255, blank=True)
    telegram_chat_id = models.CharField(max_length=255, blank=True)
    client_offline_timeout = models.PositiveIntegerField(default=60, help_text="in seconds")

    class Meta:
        verbose_name_plural = "Settings"

    def __str__(self):
        return "Global Settings"

class EmergencyMessage(models.Model):
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    duration = models.PositiveIntegerField(help_text="in seconds")
    timestamp = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Emergency message with playlist {self.playlist.name} for {self.duration} seconds"
