from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from blog.models import Category, Comment, Post
from config.demo import demo_user

POSTS = [
    ("REST API nima?", "Dasturlash", "REST API dasturlar o'rtasida ma'lumot almashish usulidir. Mijoz so'rov yuboradi, server JSON qaytaradi."),
    ("Serializer nega kerak?", "Dasturlash", "Serializer model obyektini JSON'ga aylantiradi va kelgan ma'lumotni tekshiradi."),
    ("JWT va Session farqi", "Xavfsizlik", "Session serverda saqlanadi, JWT esa mijozda turadi va har so'rovda yuboriladi."),
    ("Yaxshi parol qanday bo'ladi?", "Xavfsizlik", "Uzun, takrorlanmas va lug'atda uchramaydigan parol tanlang."),
    ("Git bilan ishlashni boshlash", "Asboblar", "commit, push va pull buyruqlari kundalik ishning asosi hisoblanadi."),
    ("Postman'da API sinash", "Asboblar", "Postman yordamida so'rov yuborib, javobni kod yozmasdan ko'rish mumkin."),
]


class Command(BaseCommand):
    help = "Namunaviy maqolalar va foydalanuvchilarni yaratadi"

    def handle(self, *args, **options):
        author = demo_user("muallif", "author")
        reader = demo_user("oquvchi", "reader")
        for title, category, body in POSTS:
            post, created = Post.objects.get_or_create(
                title=title,
                defaults={
                    "author": author,
                    "category": Category.objects.get_or_create(name=category)[0],
                    "body": body,
                    "status": Post.Status.PUBLISHED,
                },
            )
            if created:
                post.attachment.save(f"maqola_{post.pk}.txt", ContentFile(body.encode()))
                Comment.objects.create(post=post, user=reader, text="Foydali maqola, rahmat!")
        self.stdout.write(self.style.SUCCESS("Namunaviy ma'lumotlar tayyor."))
