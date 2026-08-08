from django.db import migrations, models
import django.core.validators
import django.db.models.deletion

class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Box',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='Unique Box Code (e.g. BOX-SMALL)', max_length=64, unique=True)),
                ('name', models.CharField(help_text='Box Display Name', max_length=255)),
                ('internal_length', models.FloatField(help_text='Internal Length in centimeters (cm)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('internal_width', models.FloatField(help_text='Internal Width in centimeters (cm)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('internal_height', models.FloatField(help_text='Internal Height in centimeters (cm)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('max_weight_capacity', models.FloatField(help_text='Maximum Weight Capacity in kilograms (kg)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('cost', models.DecimalField(decimal_places=2, help_text='Monetary cost of the box', max_digits=10, validators=[django.core.validators.MinValueValidator(0.0)])),
                ('is_active', models.BooleanField(default=True, help_text='Is box available for packaging recommendations?')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Shipping Box',
                'verbose_name_plural': 'Shipping Boxes',
                'ordering': ['cost', 'code'],
            },
        ),
        migrations.CreateModel(
            name='Order',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order_number', models.CharField(help_text='Unique Order Number (e.g. ORD-2026-001)', max_length=64, unique=True)),
                ('status', models.CharField(choices=[('PENDING', 'Pending Recommendation'), ('PACKED', 'Packed'), ('FAILED', 'Unpackable / Requires Manual Handling')], default='PENDING', max_length=32)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Order',
                'verbose_name_plural': 'Orders',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Product',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('sku', models.CharField(help_text='Unique Product Stock Keeping Unit (e.g. SKU-BOOK-01)', max_length=64, unique=True)),
                ('name', models.CharField(help_text='Product Display Name', max_length=255)),
                ('length', models.FloatField(help_text='Length in centimeters (cm)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('width', models.FloatField(help_text='Width in centimeters (cm)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('height', models.FloatField(help_text='Height in centimeters (cm)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('weight', models.FloatField(help_text='Weight in kilograms (kg)', validators=[django.core.validators.MinValueValidator(0.01)])),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Product',
                'verbose_name_plural': 'Products',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='RecommendationAudit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_success', models.BooleanField(default=True)),
                ('total_cost', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ('wasted_volume', models.FloatField(blank=True, help_text='Unused volume in cm³', null=True)),
                ('packing_efficiency_pct', models.FloatField(blank=True, help_text='Space efficiency %', null=True)),
                ('notes', models.TextField(blank=True, help_text='Diagnostic output or failure rationale')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('order', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='recommendations', to='shipping.order')),
                ('recommended_box', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='shipping.box')),
            ],
            options={
                'verbose_name': 'Recommendation Audit Log',
                'verbose_name_plural': 'Recommendation Audit Logs',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='OrderItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quantity', models.PositiveIntegerField(default=1, help_text='Quantity of item', validators=[django.core.validators.MinValueValidator(1)])),
                ('order', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='shipping.order')),
                ('product', models.ForeignKey(help_text='Associated product', on_delete=django.db.models.deletion.PROTECT, to='shipping.product')),
            ],
            options={
                'verbose_name': 'Order Item',
                'verbose_name_plural': 'Order Items',
            },
        ),
    ]
