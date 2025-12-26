from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from memberships.models import Membership

class Command(BaseCommand):
    help = 'Списывает ежемесячную плату со всех активных карт'

    def handle(self, *args, **options):
        now = timezone.now()
        memberships = Membership.objects.filter(
            status=Membership.Status.ACTIVE
        ).select_for_update()

        processed = 0
        blocked = 0

        for membership in memberships:
            if membership.last_charge_date is None:
                overdue_days = 30 
            else:
                overdue_days = (now - membership.last_charge_date).days

            if overdue_days >= 30:
                old_balance = membership.balance

                membership.balance -= membership.price
                membership.last_charge_date = now

                if membership.balance < 0:
                    membership.months_in_debt += 1
                else:
                    membership.months_in_debt = 0

                if membership.months_in_debt >= 2:
                    membership.status = Membership.Status.BLOCKED
                    blocked += 1
                    self.stdout.write(
                        self.style.WARNING(
                            f"Карта {membership.card_number} заблокирована из-за долга ({membership.months_in_debt} мес)"
                        )
                    )

                membership.save()
                processed += 1

                self.stdout.write(
                    f"Карта {membership.card_number}: баланс {old_balance} → {membership.balance}"
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Обработано: {processed} карт, заблокировано: {blocked}"
            )
        )