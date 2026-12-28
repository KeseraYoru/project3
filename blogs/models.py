"""数据模型：一篇文章 = 数据库里的一条 BlogPost 记录。

字段与教材 Blog / Protected Blog 一致：
- title       文章标题
- text        文章正文
- date_added  创建时间（保存时自动写入，不可手动修改）
- owner       作者，外键关联 Django 内置 User 表

文章与作者是“多对一”关系：一个用户可以写多篇文章，
每篇文章只属于一个用户。删除用户时，其文章一并删除（CASCADE）。
"""

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class BlogPost(models.Model):
    title = models.CharField("标题", max_length=120)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发布时间", auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="作者",
    )

    class Meta:
        # 首页和后台默认都按发布时间从新到旧排列
        ordering = ["-date_added"]
        verbose_name = "博客文章"
        verbose_name_plural = "博客文章"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """详情页地址，供重定向和模板中的 {{ post.get_absolute_url }} 使用。"""
        return reverse("blogs:post_detail", args=[self.pk])

    @property
    def reading_minutes(self):
        """粗略估算阅读时长：按每分钟 350 个字符计算，至少 1 分钟。"""
        return max(1, round(len(self.text) / 350))

    @property
    def is_recent(self):
        """最近三天内发布的文章，首页显示 NEW 小标签。"""
        return (timezone.now() - self.date_added).days < 3
