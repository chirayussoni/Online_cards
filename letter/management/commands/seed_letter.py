from django.core.management.base import BaseCommand
from letter.views import ensure_seed_data, DEFAULT_PHOTOS, DEFAULT_REASONS
from letter.models import LoveLetterConfig, Photo, ReasonWhyILoveYou

class Command(BaseCommand):
    help = "Seeds initial sample love letter data, photos, and reasons into the database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing data and reset to default sample data",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            self.stdout.write("Resetting data...")
            Photo.objects.all().delete()
            ReasonWhyILoveYou.objects.all().delete()
            LoveLetterConfig.objects.all().delete()

        ensure_seed_data()
        self.stdout.write(self.style.SUCCESS("Successfully seeded digital love letter data!"))
