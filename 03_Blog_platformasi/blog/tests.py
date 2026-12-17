from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase

from users.models import User

from .models import Category, Comment, Post


class BlogTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.reader = User.objects.create_user("ali", "ali@test.uz", "x")
        self.author = User.objects.create_user("lola", "lola@test.uz", "x", role="author")
        self.author2 = User.objects.create_user("nodir", "nodir@test.uz", "x", role="author")
        self.category = Category.objects.create(name="Dasturlash")
        self.post = self.make_post("Python asoslari")
        self.draft = self.make_post("Tugallanmagan", status="draft")

    def make_post(self, title, status="published"):
        return Post.objects.create(
            author=self.author, category=self.category, title=title, body="Matn", status=status
        )

    def test_draft_is_visible_only_to_author(self):
        url = f"/api/posts/{self.draft.pk}/"
        self.assertEqual(self.client.get("/api/posts/").data["count"], 1)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_authenticate(self.author)
        self.assertEqual(self.client.get("/api/posts/").data["count"], 2)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_only_author_role_can_write(self):
        data = {"title": "Yangi", "body": "Matn", "category": self.category.pk}
        self.assertEqual(self.client.post("/api/posts/", data).status_code, 401)
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.post("/api/posts/", data).status_code, 403)
        self.client.force_authenticate(self.author)
        response = self.client.post("/api/posts/", data)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual((response.data["status"], response.data["likes_count"]), ("draft", 0))

    def test_cannot_edit_others_post(self):
        self.client.force_authenticate(self.author2)
        url = f"/api/posts/{self.post.pk}/"
        self.assertEqual(self.client.patch(url, {"title": "Xaker"}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)

    def test_search_filter_ordering(self):
        django = self.make_post("Django darslari")
        django.likes.create(user=self.reader)
        self.assertEqual(self.client.get("/api/posts/", {"search": "django"}).data["count"], 1)
        data = self.client.get("/api/posts/", {"created_after": "2999-01-01"}).data
        self.assertEqual(data["count"], 0)
        results = self.client.get("/api/posts/", {"ordering": "-likes_count"}).data["results"]
        self.assertEqual(results[0]["title"], "Django darslari")

    def test_like_toggles(self):
        self.client.force_authenticate(self.reader)
        url = f"/api/posts/{self.post.pk}/like/"
        self.assertEqual(self.client.post(url).data, {"liked": True, "likes_count": 1})
        self.assertEqual(self.client.post(url).data, {"liked": False, "likes_count": 0})

    def test_comment_rules(self):
        self.client.force_authenticate(self.reader)
        data = {"post": self.post.pk, "text": "Zo'r maqola!"}
        response = self.client.post("/api/comments/", data)
        self.assertEqual(response.status_code, 201, response.data)
        url = f"/api/comments/{response.data['id']}/"
        self.client.force_authenticate(self.author2)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.client.force_authenticate(self.author)  # maqola egasi
        self.assertEqual(self.client.patch(url, {"text": "o'zgardi"}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_cannot_comment_draft(self):
        self.client.force_authenticate(self.reader)
        response = self.client.post("/api/comments/", {"post": self.draft.pk, "text": "?"})
        self.assertEqual(response.status_code, 400)

    def test_comments_of_draft_are_hidden(self):
        Comment.objects.create(post=self.draft, user=self.author, text="eslatma")
        self.assertEqual(self.client.get("/api/comments/").data["count"], 0)

    def test_attachment_upload_and_download(self):
        self.client.force_authenticate(self.author)
        url = f"/api/posts/{self.draft.pk}/"
        file = SimpleUploadedFile("kod.txt", b"print('salom')")
        response = self.client.patch(url, {"attachment": file}, format="multipart")
        self.assertTrue(response.data["has_attachment"], response.data)
        content = b"".join(self.client.get(f"{url}attachment/").streaming_content)
        self.assertEqual(content, b"print('salom')")
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.get(f"{url}attachment/").status_code, 404)

    def test_pagination(self):
        for number in range(12):
            self.make_post(f"Maqola {number}")
        data = self.client.get("/api/posts/", {"page": 2}).data
        self.assertEqual((data["count"], len(data["results"])), (13, 3))
