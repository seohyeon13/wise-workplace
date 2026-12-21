from django.db import migrations


class Migration(migrations.Migration):
    # Both feature branches add independent fields to Assessment.
    dependencies = [
        ("academy", "0002_exam_types"),
        ("academy", "0002_roles_and_courses"),
    ]
    operations = []
