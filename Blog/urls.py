"""Blog 项目的总路由。

- /admin/     Django 管理后台（超级用户录入初始文章）
- /accounts/  登录、退出、注册
- /           博客首页与文章页面（见 blogs/urls.py）
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from blogs.forms import LoginForm
from blogs.views import signup

urlpatterns = [
    path("admin/", admin.site.urls),
    # 登录 / 退出使用 Django 内置视图，只替换模板与表单文案
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="blogs/login.html",
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/signup/", signup, name="signup"),
    # 首页、文章详情、写文章、编辑文章
    path("", include("blogs.urls")),
]
