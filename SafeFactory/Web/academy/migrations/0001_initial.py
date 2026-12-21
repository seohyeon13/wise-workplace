import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Assessment',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('channel', models.CharField(choices=[('web', '웹'), ('ue', '언리얼')], default='web', max_length=8)),
                ('external', models.CharField(blank=True, max_length=64)),
                ('practice', models.BooleanField(default=False)),
                ('schedule', models.JSONField(default=list)),
                ('position', models.PositiveSmallIntegerField(default=0)),
                ('phase', models.CharField(default='movie', max_length=16)),
                ('revision', models.PositiveIntegerField(default=0)),
                ('started', models.DateTimeField(auto_now_add=True)),
                ('updated', models.DateTimeField(auto_now=True)),
                ('finished', models.DateTimeField(blank=True, null=True)),
            ],
            options={
                'ordering': ['-updated'],
            },
        ),
        migrations.CreateModel(
            name='Attempt',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.PositiveSmallIntegerField()),
                ('ordinal', models.PositiveSmallIntegerField()),
                ('mask', models.PositiveSmallIntegerField(default=0)),
                ('heard', models.PositiveSmallIntegerField(default=0)),
                ('inventory', models.JSONField(default=list)),
                ('placed', models.JSONField(default=list)),
                ('trail', models.JSONField(default=list)),
                ('actions', models.PositiveIntegerField(default=0)),
                ('order_errors', models.PositiveIntegerField(default=0)),
                ('reason_errors', models.PositiveIntegerField(default=0)),
                ('received', models.PositiveIntegerField(default=0)),
                ('quiz', models.JSONField(default=dict)),
                ('started', models.DateTimeField(auto_now_add=True)),
                ('elapsed', models.PositiveIntegerField(default=0)),
                ('closed', models.BooleanField(default=False)),
                ('assessment', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attempts', to='academy.assessment')),
            ],
            options={
                'ordering': ['ordinal'],
            },
        ),
        migrations.CreateModel(
            name='Event',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('kind', models.CharField(max_length=24)),
                ('bit', models.PositiveSmallIntegerField(default=0)),
                ('label', models.CharField(max_length=220)),
                ('result', models.CharField(max_length=20)),
                ('detail', models.CharField(blank=True, max_length=550)),
                ('at', models.DateTimeField(auto_now_add=True)),
                ('attempt', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='events', to='academy.attempt')),
            ],
            options={
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Hint',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ticket', models.UUIDField(default=uuid.uuid4)),
                ('question', models.CharField(max_length=500)),
                ('answer', models.TextField()),
                ('basis', models.CharField(max_length=250)),
                ('source', models.CharField(max_length=16)),
                ('context', models.CharField(max_length=80)),
                ('delivered', models.BooleanField(default=False)),
                ('charged', models.BooleanField(default=False)),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('attempt', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='hints', to='academy.attempt')),
            ],
            options={
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Profile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nickname', models.CharField(default='현장 점검자', max_length=40)),
                ('group', models.IntegerField(default=-1)),
                ('papers', models.JSONField(default=list)),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.AddField(
            model_name='assessment',
            name='owner',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='assessments', to='academy.profile'),
        ),
        migrations.CreateModel(
            name='Report',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('draft', models.JSONField(default=dict)),
                ('answers', models.JSONField(default=dict)),
                ('final', models.JSONField(default=dict)),
                ('version', models.PositiveIntegerField(default=0)),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('updated', models.DateTimeField(auto_now=True)),
                ('assessment', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='report', to='academy.assessment')),
            ],
        ),
        migrations.CreateModel(
            name='Edition',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('version', models.PositiveIntegerField()),
                ('final', models.JSONField()),
                ('issued', models.DateTimeField(auto_now_add=True)),
                ('report', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='editions', to='academy.report')),
            ],
        ),
        migrations.AddConstraint(
            model_name='attempt',
            constraint=models.UniqueConstraint(fields=('assessment', 'ordinal'), name='unique_round'),
        ),
        migrations.AddConstraint(
            model_name='hint',
            constraint=models.UniqueConstraint(fields=('attempt', 'ticket'), name='one_receipt'),
        ),
        migrations.AddConstraint(
            model_name='assessment',
            constraint=models.UniqueConstraint(condition=models.Q(('external', ''), _negated=True), fields=('owner', 'external'), name='unique_native_paper'),
        ),
        migrations.AddConstraint(
            model_name='edition',
            constraint=models.UniqueConstraint(fields=('report', 'version'), name='one_edition'),
        ),
    ]
