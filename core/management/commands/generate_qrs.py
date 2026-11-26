from django.core.management.base import BaseCommand
from django.conf import settings
import qrcode
import os
from core.models import TableQrToken


class Command(BaseCommand):
    help = "Generate PNG QR codes for all active tables"

    def add_arguments(self, parser):
        parser.add_argument("--base-url", default="http://127.0.0.1:8000",
                            help="Base URL (default: http://127.0.0.1:8000)")

    def handle(self, *args, **options):
        base_url = options["base_url"].rstrip("/")
        output_dir = os.path.join(settings.MEDIA_ROOT, "qr_codes")
        os.makedirs(output_dir, exist_ok=True)

        count = 0
        for qr in TableQrToken.objects.filter(active=True).select_related(
            "table__restaurant", "table__area"
        ):
            url = f"{base_url}/order/{qr.token}/"
            img = qrcode.make(url, box_size=10, border=2)
            filename = f"{qr.table.restaurant.name}_{qr.table.label}.png".replace(" ", "_").replace("/", "-")
            filepath = os.path.join(output_dir, filename)
            img.save(filepath)
            count += 1
            self.stdout.write(self.style.SUCCESS(f"✅ {qr.table.label:15} → {filepath}"))

        self.stdout.write(self.style.SUCCESS(f"\n🎉 QR {count} zimezalishwa katika {output_dir}"))
        self.stdout.write(f"\n📁 Fungua folder: {output_dir}")