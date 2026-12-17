from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from config.files import send_file

from .filters import PostFilter
from .models import Category, Comment, Like, Post
from .permissions import CommentPermission, IsAdminOrReadOnly, IsAuthorOrReadOnly
from .serializers import (
    CategorySerializer,
    CommentSerializer,
    LikeResultSerializer,
    PostSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author", "category").with_counts()
    serializer_class = PostSerializer
    permission_classes = [IsAuthorOrReadOnly]
    filterset_class = PostFilter
    search_fields = ["title", "body", "author__username"]
    ordering_fields = ["created_at", "title", "likes_count", "comments_count"]

    def get_queryset(self):
        return super().get_queryset().visible_to(self.request.user)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @extend_schema(summary="Yoqtirish yoki bekor qilish", request=None, responses=LikeResultSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(post=post, user=request.user)
        if not created:
            like.delete()
        return Response({"liked": created, "likes_count": post.likes.count()})

    @extend_schema(summary="Biriktirilgan faylni yuklab olish", responses={200: OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"], url_path="attachment", permission_classes=[AllowAny])
    def download_attachment(self, request, pk=None):
        # get_object() qoralamani begonaga ko'rsatmaydi, shuning uchun fayl ham himoyalangan
        return send_file(self.get_object().attachment)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.select_related("user", "post")
    serializer_class = CommentSerializer
    permission_classes = [CommentPermission]
    filterset_fields = ["post"]
    search_fields = ["text"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        # Faqat ko'rish mumkin bo'lgan maqolalarning izohlari
        visible_posts = Post.objects.visible_to(self.request.user)
        return super().get_queryset().filter(post__in=visible_posts)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
