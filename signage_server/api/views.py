from rest_framework import generics, views, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, BasePermission
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import ClientPC, ScheduleEntry, EmergencyMessage, Video
from .serializers import ClientPCSerializer, ScheduleEntrySerializer, EmergencyMessageSerializer
import uuid
import os
from django.http import FileResponse
from django.conf import settings
from django.views.generic import TemplateView
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.contrib.admin.views.decorators import staff_member_required

class IsClientAuthenticated(BasePermission):
    def has_permission(self, request, view):
        auth_token = request.headers.get('Authorization')
        if not auth_token:
            return False

        try:
            token = auth_token.split(' ')[1]
            client = ClientPC.objects.get(auth_token=token)
            request.client = client
            return True
        except (ClientPC.DoesNotExist, IndexError):
            return False

class ClientRegistrationView(generics.CreateAPIView):
    queryset = ClientPC.objects.all()
    serializer_class = ClientPCSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        token = uuid.uuid4().hex
        ip_address = self.request.META.get('REMOTE_ADDR')
        serializer.save(auth_token=token, last_heartbeat=timezone.now(), is_online=True, ip_address=ip_address)

class ScheduleView(generics.ListAPIView):
    serializer_class = ScheduleEntrySerializer
    permission_classes = [IsClientAuthenticated]

    def get_queryset(self):
        client = self.request.client
        if not client.group:
            return ScheduleEntry.objects.none()

        now = timezone.now()
        return ScheduleEntry.objects.filter(group=client.group, start_time__lte=now, end_time__gte=now)

class HeartbeatView(views.APIView):
    permission_classes = [IsClientAuthenticated]

    def post(self, request, *args, **kwargs):
        client = request.client
        client.last_heartbeat = timezone.now()
        client.is_online = True

        ip_address = request.META.get('REMOTE_ADDR')
        if client.ip_address != ip_address:
            client.ip_address = ip_address

        client.save(update_fields=['last_heartbeat', 'is_online', 'ip_address'])
        return Response(status=status.HTTP_200_OK)

class EmergencyView(generics.ListAPIView):
    serializer_class = EmergencyMessageSerializer
    permission_classes = [IsClientAuthenticated]

    def get_queryset(self):
        now = timezone.now()
        active_emergency = EmergencyMessage.objects.filter(is_active=True).order_by('-timestamp').first()

        if active_emergency:
            if now < active_emergency.timestamp + timezone.timedelta(seconds=active_emergency.duration):
                return [active_emergency]

        return EmergencyMessage.objects.none()

class VideoDownloadView(views.APIView):
    permission_classes = [IsClientAuthenticated]

    def get(self, request, video_id, *args, **kwargs):
        video = get_object_or_404(Video, pk=video_id)
        file_path = os.path.join(settings.MEDIA_ROOT, video.file.name)

        if os.path.exists(file_path):
            return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=video.file.name.split('/')[-1])
        else:
            return Response(status=status.HTTP_404_NOT_FOUND)

@method_decorator(staff_member_required, name='dispatch')
class CalendarView(TemplateView):
    template_name = 'api/calendar.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Schedule Calendar'
        return context

@staff_member_required
def calendar_data(request):
    schedule_entries = ScheduleEntry.objects.all()
    events = []
    for entry in schedule_entries:
        events.append({
            'title': f"{entry.playlist.name} for {entry.group.name}",
            'start': entry.start_time.isoformat(),
            'end': entry.end_time.isoformat(),
            'id': entry.id
        })
    return JsonResponse(events, safe=False)
