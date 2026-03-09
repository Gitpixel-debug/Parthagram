from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),

    # API endpoint for liking/unliking a post via AJAX.
    path("like/<int:post_id>", views.like_post, name="like_post"),
    
    # URL for following a user and leads them to their profile
    path("follow/<str:username>", views.follow, name="follow"),

    # URL for viewing a specific user's profile.
    path("profile/<str:username>", views.profile, name="profile"),
]

# Add this to serve media files during development.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)