# This migration is intentionally a no-op.
# It was previously ALTER COLUMN id TYPE uuid, but PostgreSQL cannot cast
# bigint to uuid. We reverted the field to BigAutoField, so this migration
# does nothing but maintains the migration chain for 0019+.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0017_restaurantcredibility_rating_staffperformance"),
    ]

    operations = [
        # No operations - migration chain placeholder
    ]
