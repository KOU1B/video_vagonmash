from rest_framework import serializers
from .models import Video, ClientPC, ScheduleEntry, Playlist, EmergencyMessage

class VideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = '__all__'

class PlaylistSerializer(serializers.ModelSerializer):
    videos = VideoSerializer(many=True, read_only=True)
    class Meta:
        model = Playlist
        fields = '__all__'

class ScheduleEntrySerializer(serializers.ModelSerializer):
    playlist = PlaylistSerializer(read_only=True)
    class Meta:
        model = ScheduleEntry
        fields = '__all__'

class ClientPCSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientPC
        fields = ['id', 'name', 'group', 'last_heartbeat', 'is_online', 'ip_address']
        read_only_fields = ['last_heartbeat', 'is_online']

class EmergencyMessageSerializer(serializers.ModelSerializer):
    playlist = PlaylistSerializer(read_only=True)
    class Meta:
        model = EmergencyMessage
        fields = '__all__'
