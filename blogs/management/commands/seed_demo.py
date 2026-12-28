"""一次性准备演示数据：两个账号 + 两篇初始文章。

用法（在已执行 migrate 之后）：
    python manage.py seed_demo

命令是幂等的：已存在的用户或文章不会重复创建。
对应作业要求里的“创建超级用户并在 admin 录入两篇文章”，
这里把同样的数据做成命令，方便老师/助教在同一条命令里复现。
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from blogs.models import BlogPost

DEMO_PASSWORD = "BlogDemo2026!"

INITIAL_POSTS = [
    {
        "title": "把 NumPy 的广播想成“贴标签”",
        "text": (
            "刚开始学 NumPy 时，我最不习惯的是：形状不一样的两个数组，居然可以直接相加。\n\n"
            "比如一个 (3, 4) 的矩阵加上一个 (4,) 的向量。一开始我觉得这是“魔法”，"
            "后来把广播（broadcasting）想成“贴标签”，就顺多了：短的数组会自动沿着缺少的那一维复制自己，"
            "像给每一行都贴上同一张标签，直到两个数组的形状对齐。\n\n"
            "当然，规则不是随便复制。从最后一维往前比，每一维要么相等，要么其中一个是 1，"
            "否则就会报错。记住这一条，比死背各种例子有用。\n\n"
            "下一次画图之前，我会先打印两个数组的 shape，再决定要不要 reshape。这个习惯救了我好几次。"
        ),
    },
    {
        "title": "傍晚六点的深大操场",
        "text": (
            "这周有三天的傍晚，我都是六点从图书馆出来，绕到操场走两圈再回宿舍。\n\n"
            "六点的操场很热闹：跑步的人戴着耳机，草坪边有人在练吉他，看台上放着还没收的书包。"
            "太阳落得很快，十分钟前还是金色，转眼就只剩天边一条橘红色的线。\n\n"
            "我忽然觉得，写代码和跑步有点像：都不需要一开始就看见终点，只要先把今天这一段走完。"
            "很多想不通的问题，也是在走到第二圈的时候突然有了答案。\n\n"
            "所以这篇文章没什么技术含量，只是提醒自己：别一直坐在屏幕前，偶尔也去操场上吹吹风。"
        ),
    },
]


class Command(BaseCommand):
    help = "创建演示账号（li_caiyang / kai）与两篇初始文章，可重复执行。"

    def handle(self, *args, **options):
        author, created = User.objects.get_or_create(
            username="li_caiyang",
            defaults={
                "first_name": "李采阳",
                "email": "li_caiyang@example.com",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            author.set_password(DEMO_PASSWORD)
            author.save()
            self.stdout.write(self.style.SUCCESS(f"已创建超级用户 li_caiyang（密码：{DEMO_PASSWORD}）"))
        else:
            self.stdout.write("已存在用户 li_caiyang，跳过创建。")

        other, created = User.objects.get_or_create(
            username="kai",
            defaults={"first_name": "陈凯", "email": "kai@example.com"},
        )
        if created:
            other.set_password(DEMO_PASSWORD)
            other.save()
            self.stdout.write(self.style.SUCCESS(f"已创建普通用户 kai（密码：{DEMO_PASSWORD}）"))
        else:
            self.stdout.write("已存在用户 kai，跳过创建。")

        if BlogPost.objects.exists():
            self.stdout.write("数据库中已有文章，跳过初始文章。")
            return

        for item in INITIAL_POSTS:
            BlogPost.objects.create(title=item["title"], text=item["text"], owner=author)
            self.stdout.write(self.style.SUCCESS(f"已发布文章：{item['title']}"))

        self.stdout.write(self.style.SUCCESS("演示数据准备完成。运行 python manage.py runserver 后访问 http://127.0.0.1:8000/"))
