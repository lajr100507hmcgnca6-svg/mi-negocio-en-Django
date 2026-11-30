from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('tienda', '0002_producto_validators'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='cliente',
            options={
                'ordering': ['nombre'],
                'verbose_name': 'Cliente',
                'verbose_name_plural': 'Clientes',
            },
        ),
    ]
