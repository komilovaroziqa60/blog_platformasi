from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("posts", views.PostViewSet)
router.register("categories", views.CategoryViewSet)
router.register("comments", views.CommentViewSet)

urlpatterns = router.urls
