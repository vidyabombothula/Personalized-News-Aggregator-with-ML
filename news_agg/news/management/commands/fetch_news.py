
from django.core.management.base import BaseCommand
from news.services import fetch_top_headlines
class Command(BaseCommand):
    help = "Fetch latest top headlines (by category)"
    def add_arguments(self, parser):
        parser.add_argument('--country', default='in')
        parser.add_argument('--categories', default='technology,business,sports,science,entertainment,health')
    def handle(self, *args, **opts):
        country = opts['country']
        cats = [c.strip() for c in opts['categories'].split(',') if c.strip()]
        total=0
        for c in cats:
            try:
                saved = fetch_top_headlines(country=country, category=c, page_size=40)
                total += len(saved)
                self.stdout.write(self.style.SUCCESS(f"[{c}] saved {len(saved)}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"[{c}] {e}"))
        self.stdout.write(self.style.SUCCESS(f"Total saved: {total}"))
