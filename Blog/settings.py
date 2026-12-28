"""Django settings for the Blog project.

项目三：个人博客（Django）
- 项目包名：Blog
- 应用名：blogs
本地开发默认使用 SQLite，无需额外安装数据库。
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# 开发用密钥。部署到公网时请通过环境变量 DJANGO_SECRET_KEY 覆盖。
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-xdt*1ef#&y28*$oehitq_12f+g@*wd4#+-h*o@b!%0$w&i)w*r",
)

# 本地演示保持 True；部署时通过 DJANGO_DEBUG=0 关闭调试信息。
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", "testserver"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # 本实验的业务应用：博客文章、表单与页面
    "blogs.apps.BlogsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "Blog.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "Blog.wsgi.application"

# 默认使用 SQLite：数据保存在项目根目录的 db.sqlite3 中。
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# 界面与时间都使用中文 / 北京时间。
LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# 登录相关的默认跳转：
# 未登录访问受保护页面时，跳转到 /accounts/login/?next=...
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "blogs:home"
LOGOUT_REDIRECT_URL = "blogs:home"
