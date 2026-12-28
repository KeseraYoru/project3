"""博客应用路由（被 Blog/urls.py 挂载在根路径下）。"""

from django.urls import path

from . import views

app_name = "blogs"

urlpatterns = [
    # 首页：个人介绍 + 全部文章
    path("", views.home, name="home"),
    # 写新文章（未登录会被重定向到登录页）
    path("posts/new/", views.post_create, name="post_create"),
    # 文章详情：公开阅读
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),
    # 编辑文章：仅作者本人可访问
    path("posts/<int:pk>/edit/", views.post_edit, name="post_edit"),
]
