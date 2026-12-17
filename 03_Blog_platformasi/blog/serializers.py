from rest_framework import serializers

from .models import Category, Comment, Post


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class PostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    likes_count = serializers.IntegerField(read_only=True, default=0)
    comments_count = serializers.IntegerField(read_only=True, default=0)
    has_attachment = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id", "title", "body", "category", "category_name", "author_name", "status",
            "cover", "attachment", "has_attachment", "likes_count", "comments_count",
            "created_at", "updated_at",
        ]
        # Faylni olish uchun alohida /attachment/ manzili bor
        extra_kwargs = {"attachment": {"write_only": True}}

    def get_has_attachment(self, post) -> bool:
        return bool(post.attachment)


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "post", "username", "text", "created_at"]

    def validate_post(self, post):
        if self.instance and self.instance.post_id != post.pk:
            raise serializers.ValidationError("Izohni boshqa maqolaga ko'chirib bo'lmaydi.")
        if post.status != Post.Status.PUBLISHED:
            raise serializers.ValidationError("Qoralamaga izoh yozib bo'lmaydi.")
        return post


class LikeResultSerializer(serializers.Serializer):
    liked = serializers.BooleanField()
    likes_count = serializers.IntegerField()
