from django.contrib.auth.decorators import login_required
from django.db.models import Count, Exists, OuterRef
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login, logout
import json

from .models import User, Post

@login_required
def index(request):
    """
    Handles the creation of new posts and displays all posts.
    Requires the user to be authenticated.
    """
    if request.method == "POST":
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            Post.objects.create(title=title, content=content, author=request.user)
            return redirect("index")
        else:
            posts_qs = Post.objects.all().order_by("-timestamp")
            
            # Use annotation for efficient counting, but use a new name.
            posts = posts_qs.annotate(
                annotated_likes_count=Count('likers'),
                is_liked=Exists(Post.likers.through.objects.filter(post_id=OuterRef('pk'), user=request.user))
            ).select_related('author')

            return render(request, "network/index.html", {
                "posts": posts,
                "message": "Title and content are required."
            })
    else:
        posts_qs = Post.objects.all().order_by("-timestamp")
        
        # Use annotation here with the new name.
        posts = posts_qs.annotate(
            annotated_likes_count=Count('likers'),
            is_liked=Exists(Post.likers.through.objects.filter(post_id=OuterRef('pk'), user=request.user))
        ).select_related('author')

        return render(request, "network/index.html", {
            "posts": posts
        })


@require_POST
def like_post(request, post_id):
    """
    An API endpoint to handle liking a post via AJAX.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "User is not authenticated."}, status=401)

    post = get_object_or_404(Post, pk=post_id)
    
    # Assuming 'likers' is a ManyToManyField
    if request.user in post.likers.all():
        post.likers.remove(request.user)
        is_liked = False
    else:
        post.likers.add(request.user)
        is_liked = True
    
    return JsonResponse({
        "likes": post.likers.count(),
        "is_liked": is_liked
    })

@require_POST
def follow(request, username):

    if not request.user.is_authenticated:
        return jsonResponse({"error": "User is not authenticated"}, status=401)
    profile_user = get_object_or_404(User, username=username)
    
    if request.user in profile_user.followers.all():
        profile_user.followers.remove(request.user)
        is_followed=False
    else:
        profile_user.followers.add(request.user)
        is_followed=True

    return JsonResponse({
        "followers": profile_user.followers.count(),
        "is_followed": is_followed
    })


def profile(request, username):
    """
    Displays a specific user's profile and their posts.
    """
    profile_user = get_object_or_404(User, username=username)
    posts = profile_user.posts.all().order_by("-timestamp")
    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "followers": profile_user.followers_count,
        "following": profile_user.following_count,
        "posts": posts,
    })


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("index")
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]

        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return redirect("index")
    else:
        return render(request, "network/register.html")