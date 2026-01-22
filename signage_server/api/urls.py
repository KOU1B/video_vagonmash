from django.urls import path
from .views import (
    ClientRegistrationView,
    ScheduleView,
    HeartbeatView,
    EmergencyView,
    VideoDownloadView,
    CalendarView,
    calendar_data,
)

urlpatterns = [
    path('register/', ClientRegistrationView.as_view(), name='client-register'),
    path('schedule/calendar/', CalendarView.as_view(), name='calendar-view'),
    path('schedule/calendar-data/', calendar_data, name='calendar-data'),
    path('schedule/', ScheduleView.as_view(), name='schedule'),
    path('heartbeat/', HeartbeatView.as_view(), name='heartbeat'),
    path('emergency/', EmergencyView.as_view(), name='emergency'),
    path('videos/<int:video_id>/', VideoDownloadView.as_view(), name='video-download'),
]
