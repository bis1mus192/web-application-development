# Миграция добавляет число страниц; preserve_default=False не оставляет временный default в модели.
from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):
    dependencies = [('library', '0001_initial')]
    operations = [
        migrations.AddField(
            model_name='book', name='pages',
            field=models.PositiveIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)]),
            preserve_default=False,
        ),
    ]
