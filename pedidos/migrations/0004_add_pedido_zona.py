# Generated migration: re-add zona field removed by 0003
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('pedidos', '0003_remove_pedido_zona'),
    ]

    operations = [
        migrations.AddField(
            model_name='pedido',
            name='zona',
            field=models.CharField(max_length=100, null=True, blank=True),
        ),
    ]
