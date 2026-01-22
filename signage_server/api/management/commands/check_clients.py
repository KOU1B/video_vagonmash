import requests
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from api.models import ClientPC, Settings

class Command(BaseCommand):
    help = 'Checks for offline clients and sends notifications'

    def send_telegram_notification(self, message):
        try:
            settings = Settings.objects.first()
            if settings and settings.telegram_bot_token and settings.telegram_chat_id:
                token = settings.telegram_bot_token
                chat_id = settings.telegram_chat_id
                url = f"https://api.telegram.org/bot{token}/sendMessage"
                payload = {
                    'chat_id': chat_id,
                    'text': message,
                    'parse_mode': 'HTML'
                }
                response = requests.post(url, json=payload)
                if response.status_code != 200:
                    self.stdout.write(self.style.ERROR(f"Failed to send Telegram message: {response.text}"))
        except Settings.DoesNotExist:
            self.stdout.write(self.style.WARNING("Telegram settings not found."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"An error occurred while sending Telegram notification: {e}"))

    def handle(self, *args, **options):
        try:
            settings = Settings.objects.first()
            if not settings:
                self.stdout.write(self.style.WARNING("Settings not configured. Skipping client check."))
                return

            offline_timeout = timedelta(seconds=settings.client_offline_timeout)

            # Find clients that are marked as online but haven't sent a heartbeat recently
            potentially_offline_clients = ClientPC.objects.filter(
                is_online=True,
                last_heartbeat__lt=timezone.now() - offline_timeout
            )

            if not potentially_offline_clients.exists():
                self.stdout.write(self.style.SUCCESS('All online clients are responsive.'))
                return

            for client in potentially_offline_clients:
                client.is_online = False
                client.save()

                message = f"<b>Client Offline Alert</b>\n\n" \
                          f"<b>Name:</b> {client.name}\n" \
                          f"<b>Group:</b> {client.group.name if client.group else 'N/A'}\n" \
                          f"<b>Last Seen:</b> {client.last_heartbeat.strftime('%Y-%m-%d %H:%M:%S')}"

                self.send_telegram_notification(message)
                self.stdout.write(self.style.SUCCESS(f"Client '{client.name}' marked as offline and notification sent."))

        except Settings.DoesNotExist:
             self.stdout.write(self.style.WARNING("Settings not configured. Cannot check clients."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"An error occurred: {e}"))
