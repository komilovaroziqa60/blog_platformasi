import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import config.storage
import config.validators


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="Nomi")),
            ],
            options={"verbose_name": "Rukn", "verbose_name_plural": "Ruknlar", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Post",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200, verbose_name="Sarlavha")),
                ("body", models.TextField(verbose_name="Matn")),
                ("cover", models.ImageField(blank=True, upload_to="covers/", validators=[config.validators.validate_file_size], verbose_name="Rasm")),
                ("attachment", models.FileField(blank=True, storage=config.storage.private_storage, upload_to="attachments/", validators=[django.core.validators.FileExtensionValidator(["pdf", "docx", "txt", "zip"]), config.validators.validate_file_size], verbose_name="Biriktirilgan fayl")),
                ("status", models.CharField(choices=[("draft", "Qoralama"), ("published", "Chop etilgan")], default="draft", max_length=20, verbose_name="Holati")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Yangilangan")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="posts", to=settings.AUTH_USER_MODEL, verbose_name="Muallif")),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="posts", to="blog.category", verbose_name="Rukn")),
            ],
            options={"verbose_name": "Maqola", "verbose_name_plural": "Maqolalar", "ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="Comment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField(max_length=2000, verbose_name="Matn")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Vaqti")),
                ("post", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to="blog.post", verbose_name="Maqola")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to=settings.AUTH_USER_MODEL, verbose_name="Kim yozgan")),
            ],
            options={"verbose_name": "Izoh", "verbose_name_plural": "Izohlar", "ordering": ["created_at", "id"]},
        ),
        migrations.CreateModel(
            name="Like",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("post", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="likes", to="blog.post", verbose_name="Maqola")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="likes", to=settings.AUTH_USER_MODEL, verbose_name="Kim yoqtirgan")),
            ],
            options={
                "verbose_name": "Yoqtirish",
                "verbose_name_plural": "Yoqtirishlar",
                "constraints": [models.UniqueConstraint(fields=("post", "user"), name="one_like_per_user")],
            },
        ),
    ]
