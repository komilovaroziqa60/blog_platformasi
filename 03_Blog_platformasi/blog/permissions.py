from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or bool(request.user and request.user.is_staff)


class IsAuthorOrReadOnly(BasePermission):
    """Maqolani muallif yozadi, faqat egasi o'zgartiradi."""

    message = "Bu amal faqat maqola muallifi uchun."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return user.is_authenticated and (user.is_staff or user.role == "author")

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_staff or obj.author_id == request.user.id


class CommentPermission(BasePermission):
    """Izoh egasi o'zgartiradi va o'chiradi, maqola egasi faqat o'chira oladi."""

    message = "Siz bu izohni o'zgartira olmaysiz."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        user = request.user
        if request.method in SAFE_METHODS or obj.user_id == user.id:
            return True
        return request.method == "DELETE" and (user.is_staff or obj.post.author_id == user.id)
