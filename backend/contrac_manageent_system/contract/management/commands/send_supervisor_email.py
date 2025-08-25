from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from contract.models import Supervisor, Contract
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Send notifications to supervisors about contracts nearing expiration or expired'

    def handle(self, *args, **kwargs):
        supervisors = Supervisor.objects.all()
        if not supervisors.exists():
            self.stdout.write(self.style.WARNING('No supervisors found.'))
            return

        today = timezone.now().date()
        reminder_days = 7  # number of days before expiration to send a reminder

        # Contracts nearing expiration
        contracts_near_expiry = Contract.objects.filter(
            end_date__gte=today,
            end_date__lte=today + timedelta(days=reminder_days)
        )

        # Contracts already expired
        expired_contracts = Contract.objects.filter(end_date__lt=today)

        sent_count = 0
        for sup in supervisors:
            if sup.email:
                try:
                    message_lines = ['Hello, here are the contract updates:\n']

                    if contracts_near_expiry.exists():
                        message_lines.append("Contracts nearing expiration:")
                        for contract in contracts_near_expiry:
                            days_left = (contract.end_date - today).days
                            message_lines.append(
                                f"- {contract.title} (ends on {contract.end_date}, {days_left} day(s) left)"
                            )
                        message_lines.append("")  # blank line

                    if expired_contracts.exists():
                        message_lines.append("Expired contracts:")
                        for contract in expired_contracts:
                            message_lines.append(
                                f"- {contract.title} (expired on {contract.end_date})"
                            )

                    if not contracts_near_expiry.exists() and not expired_contracts.exists():
                        message_lines.append("No contracts are nearing expiration or expired.")

                    message = "\n".join(message_lines)

                    send_mail(
                        subject='Contract Expiration Notification',
                        message=message,
                        from_email='adib99542@gmail.com',
                        recipient_list=[sup.email],
                        fail_silently=False,
                    )
                    sent_count += 1
                    self.stdout.write(self.style.SUCCESS(f'Email sent to {sup.email}'))

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Failed to send email to {sup.email}: {e}'))
            else:
                self.stdout.write(self.style.WARNING(f'Supervisor {sup} has no email. Skipping.'))

        self.stdout.write(self.style.SUCCESS(f'Total emails sent: {sent_count}'))
