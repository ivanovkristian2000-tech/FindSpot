from django.core.management.base import BaseCommand

from apps.reservations.services import ReservationService


class Command(BaseCommand):

    help = "Expire pending and complete finished reservations"

    def handle(self, *args, **options):
        result = ReservationService.sync_statuses()

        self.stdout.write(
            self.style.SUCCESS(
                f"Expired: {result['expired']}, "
                f"Completed: {result['completed']}"
            )
        )