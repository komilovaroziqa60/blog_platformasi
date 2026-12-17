from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

from config.storage import private_storage
from config.validators import validate_file_size


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)

    class Meta:
        verbose_name = "Rukn"
        verbose_name_plural = "Ruknlar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Post.Status.PUBLISHED)

    def visible_to(self, user):
        """Chop etilganlar va foydalanuvchining o'z qoralamalari."""
        visible = models.Q(status=Post.Status.PUBLISHED)
        if user.is_authenticated:
            visible |= models.Q(author=user)
        return self.filter(visible)

    def with_counts(self):
        return self.annotate(
            likes_count=models.Count("likes", distinct=True),
            comments_count=models.Count("comments", distinct=True),
        ).order_by("-created_at", "-id")  # Count bilan Meta.ordering ishlamaydi


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Qoralama"
        PUBLISHED = "published", "Chop etilgan"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Muallif",
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="posts", verbose_name="Rukn"
    )
    title = models.CharField("Sarlavha", max_length=200)
    body = models.TextField("Matn")
    cover = models.ImageField(
        "Rasm", upload_to="covers/", blank=True, validators=[validate_file_size]
    )
    attachment = models.FileField(
        "Biriktirilgan fayl",
        upload_to="attachments/",
        storage=private_storage,
        blank=True,
        validators=[FileExtensionValidator(["pdf", "docx", "txt", "zip"]), validate_file_size],
    )
    status = models.CharField(
        "Holati", max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)
    updated_at = models.DateTimeField("Yangilangan", auto_now=True)

    objects = PostQuerySet.as_manager()

    class Meta:
        verbose_name = "Maqola"
        verbose_name_plural = "Maqolalar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class Comment(models.Model):
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="comments", verbose_name="Maqola"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Kim yozgan",
    )
    text = models.TextField("Matn", max_length=2000)
    created_at = models.DateTimeField("Vaqti", auto_now_add=True)

    class Meta:
        verbose_name = "Izoh"
        verbose_name_plural = "Izohlar"
        ordering = ["created_at", "id"]

    def __str__(self):
        return self.text[:50]


class Like(models.Model):
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="likes", verbose_name="Maqola"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="likes",
        verbose_name="Kim yoqtirgan",
    )

    class Meta:
        verbose_name = "Yoqtirish"
        verbose_name_plural = "Yoqtirishlar"
        constraints = [
            models.UniqueConstraint(fields=["post", "user"], name="one_like_per_user")
        ]

    def __str__(self):
        return f"{self.user} - {self.post}"
