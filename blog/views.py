from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from datetime import datetime, timedelta
from .models import Post, Category, Tag
from .forms import PostForm, CommentForm


def home(request):
    # Eng yangi postlar
    latest_posts = Post.objects.filter(is_approved=True).order_by('-created_at')[:5]

    # Eng ko'p ko'rilgan postlar
    most_viewed = Post.objects.filter(is_approved=True).order_by('-views')[:5]

    # Haftaning eng ommabop postlari
    week_ago = datetime.now() - timedelta(days=7)
    weekly_popular = Post.objects.filter(
        is_approved=True,
        created_at__gte=week_ago
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-comment_count', '-views')[:5]

    # Oyning eng ommabop postlari
    month_ago = datetime.now() - timedelta(days=30)
    monthly_popular = Post.objects.filter(
        is_approved=True,
        created_at__gte=month_ago
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-comment_count', '-views')[:5]

    # Tavsiya qilingan postlar
    recommended = Post.objects.filter(
        is_approved=True
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-comment_count', '-views')[:5]

    # Kategoriyalar
    categories = Category.objects.annotate(
        post_count=Count('posts', filter=Q(posts__is_approved=True))
    )

    # Teglar
    tags = Tag.objects.all()

    context = {
        'latest_posts': latest_posts,
        'most_viewed': most_viewed,
        'weekly_popular': weekly_popular,
        'monthly_popular': monthly_popular,
        'recommended': recommended,
        'categories': categories,
        'tags': tags,
    }
    return render(request, 'blog/home.html', context)


def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id, is_approved=True)
    post.views += 1
    post.save()

    comments = post.comments.all()

    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()
            return redirect('post_detail', post_id=post.id)
    else:
        form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'form': form
    }
    return render(request, 'blog/post_detail.html', context)


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.is_approved = False
            post.save()
            form.save_m2m()  # tags uchun
            return redirect('home')
    else:
        form = PostForm()

    return render(request, 'blog/create_post.html', {'form': form})