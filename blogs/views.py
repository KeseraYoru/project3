"""视图：页面与权限规则。

权限一览：
- 首页、文章详情：任何人（包括未登录访客）都能看；
- 写新文章：必须登录，保存时把当前登录用户设为 owner；
- 编辑文章：必须登录，且当前用户必须是这篇文章的 owner，
  否则在读取/处理表单之前就返回 403。

核心思路：页面上“是否显示编辑按钮”只是体验，
真正的权限判断一定在服务器端视图里完成。
"""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm, SignupForm
from .models import BlogPost


def home(request):
    """首页：公开的个人介绍 + 全部文章（Meta.ordering 已按日期倒序）。"""
    posts = BlogPost.objects.select_related("owner").all()
    context = {
        "posts": posts,
        "post_count": posts.count(),
        "latest_post": posts.first(),
    }
    return render(request, "blogs/home.html", context)


def post_detail(request, pk):
    """文章详情：公开阅读；只有作者本人能看到“编辑”按钮。"""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    can_edit = request.user.is_authenticated and post.owner_id == request.user.id
    return render(
        request,
        "blogs/post_detail.html",
        {"post": post, "can_edit": can_edit},
    )


@login_required
def post_create(request):
    """写新文章：保存时新增一条记录，owner 固定为当前登录用户。"""
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)  # 先不写库，补上 owner
            post.owner = request.user
            post.save()                    # date_added 由 auto_now_add 自动写入
            messages.success(request, "文章已发布，首页和详情页都可以看到了。")
            return redirect("blogs:post_detail", pk=post.pk)
    else:
        form = BlogPostForm()

    return render(
        request,
        "blogs/post_form.html",
        {
            "form": form,
            "page_title": "写一篇新文章",
            "page_kicker": "NEW POST",
            "page_desc": "标题写清楚，正文慢慢写。发布后，它会按时间出现在首页。",
            "submit_label": "发布文章",
            "cancel_url": "blogs:home",
        },
    )


@login_required
def post_edit(request, pk):
    """编辑文章：只允许作者本人；在绑定/校验表单之前先检查所有权。"""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)

    # 关键的所有权检查：不是作者就立刻拒绝，连表单都不处理。
    if post.owner_id != request.user.id:
        return render(request, "blogs/403.html", {"post": post}, status=403)

    if request.method == "POST":
        # instance=post 表示校验通过后更新同一条记录，而不是新增。
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save()
            messages.success(request, "修改已保存，刷新后仍然是这篇新标题。")
            return redirect("blogs:post_detail", pk=post.pk)
    else:
        # GET：把原有的标题和正文填进表单
        form = BlogPostForm(instance=post)

    return render(
        request,
        "blogs/post_form.html",
        {
            "form": form,
            "post": post,
            "page_title": "编辑文章",
            "page_kicker": "EDIT POST",
            "page_desc": f"正在编辑《{post.title}》。保存后只更新这一篇文章，不会新增。",
            "submit_label": "保存修改",
            "cancel_url": "blogs:post_detail",
            "cancel_pk": post.pk,
        },
    )


def signup(request):
    """注册新账号：成功后自动登录，方便演示多账号之间的权限差异。"""
    if request.user.is_authenticated:
        return redirect("blogs:home")

    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"欢迎，{user.username}！账号创建成功，已为你登录。")
            return redirect("blogs:home")
    else:
        form = SignupForm()

    return render(request, "blogs/signup.html", {"form": form})
