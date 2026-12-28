"""自动化测试：覆盖项目三要求的公开阅读、发文、编辑与所有权规则。

运行方式：
    python manage.py test
"""

from datetime import timedelta
from urllib.parse import parse_qs, urlparse

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost


class BlogPostModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password="test-password-123")

    def test_str_and_absolute_url(self):
        post = BlogPost.objects.create(title="第一篇", text="正文", owner=self.user)
        self.assertEqual(str(post), "第一篇")
        self.assertEqual(post.get_absolute_url(), f"/posts/{post.pk}/")

    def test_date_added_is_set_automatically_and_ordering_is_newest_first(self):
        older = BlogPost.objects.create(title="旧文章", text="旧", owner=self.user)
        newer = BlogPost.objects.create(title="新文章", text="新", owner=self.user)
        BlogPost.objects.filter(pk=older.pk).update(
            date_added=timezone.now() - timedelta(days=2)
        )
        self.assertEqual(
            list(BlogPost.objects.values_list("title", flat=True)),
            ["新文章", "旧文章"],
        )
        self.assertIsNotNone(newer.date_added)


class PublicPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            "li_caiyang", password="test-password-123", first_name="李采阳"
        )
        cls.post1 = BlogPost.objects.create(
            title="较新的文章", text="第一篇正文。\n\n第二段。", owner=cls.author
        )
        cls.post2 = BlogPost.objects.create(
            title="较早的文章", text="旧正文", owner=cls.author
        )
        BlogPost.objects.filter(pk=cls.post1.pk).update(
            date_added=timezone.now()
        )
        BlogPost.objects.filter(pk=cls.post2.pk).update(
            date_added=timezone.now() - timedelta(days=3)
        )

    def test_home_is_public_and_lists_every_post_by_date_desc(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "李采阳")
        self.assertContains(response, "全部文章")
        posts = list(response.context["posts"])
        self.assertEqual([p.pk for p in posts], [self.post1.pk, self.post2.pk])
        self.assertContains(response, "较新的文章")
        self.assertContains(response, "较早的文章")

    def test_post_detail_is_public_and_shows_full_text(self):
        response = self.client.get(self.post1.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "第一篇正文。")
        self.assertContains(response, "第二段。")
        self.assertFalse(response.context["can_edit"])

    def test_missing_post_returns_404(self):
        self.assertEqual(self.client.get("/posts/99999/").status_code, 404)


class AuthenticationGateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user("alice", password="test-password-123")
        cls.post = BlogPost.objects.create(title="标题", text="正文", owner=cls.author)

    def assertRedirectsToLogin(self, response, expected_next):
        self.assertEqual(response.status_code, 302)
        parsed = urlparse(response["Location"])
        self.assertEqual(parsed.path, reverse("login"))
        self.assertEqual(parse_qs(parsed.query).get("next"), [expected_next])

    def test_guest_cannot_open_create_page(self):
        response = self.client.get(reverse("blogs:post_create"))
        self.assertRedirectsToLogin(response, reverse("blogs:post_create"))

    def test_guest_post_to_create_view_does_not_create_post(self):
        response = self.client.post(
            reverse("blogs:post_create"), {"title": "访客文章", "text": "不应保存"}
        )
        self.assertRedirectsToLogin(response, reverse("blogs:post_create"))
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_guest_cannot_open_or_submit_edit_page(self):
        url = reverse("blogs:post_edit", args=[self.post.pk])
        self.assertRedirectsToLogin(self.client.get(url), url)
        self.assertRedirectsToLogin(
            self.client.post(url, {"title": "篡改", "text": "篡改"}), url
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "标题")


class CreateEditTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            "li_caiyang", password="test-password-123", first_name="李采阳"
        )
        cls.other = User.objects.create_user("kai", password="test-password-123")
        cls.post = BlogPost.objects.create(
            title="原标题", text="原正文", owner=cls.author
        )

    def test_logged_in_user_can_create_post_with_self_as_owner(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("blogs:post_create"),
            {"title": "新文章标题", "text": "新文章正文\n\n第二段"},
        )
        new_post = BlogPost.objects.exclude(pk=self.post.pk).get()
        self.assertRedirects(response, new_post.get_absolute_url())
        self.assertEqual(new_post.title, "新文章标题")
        self.assertEqual(new_post.owner, self.author)
        self.assertIsNotNone(new_post.date_added)
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_owner_sees_edit_link_on_detail_page(self):
        self.client.force_login(self.author)
        response = self.client.get(self.post.get_absolute_url())
        self.assertTrue(response.context["can_edit"])
        self.assertContains(response, reverse("blogs:post_edit", args=[self.post.pk]))
        self.assertContains(response, "编辑这篇文章")

    def test_create_form_rejects_blank_fields(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("blogs:post_create"), {"title": "   ", "text": "   "}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.assertTrue(response.context["form"].errors)
        self.assertContains(response, "请填写文章标题")
        self.assertContains(response, "请填写文章正文")

    def test_owner_edit_form_is_prefilled(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse("blogs:post_edit", args=[self.post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "原标题")
        self.assertContains(response, "原正文")

    def test_owner_can_edit_and_record_is_updated_not_duplicated(self):
        self.client.force_login(self.author)
        original_date = self.post.date_added
        response = self.client.post(
            reverse("blogs:post_edit", args=[self.post.pk]),
            {"title": "修改后的标题", "text": "修改后的正文"},
        )
        self.assertRedirects(response, self.post.get_absolute_url())
        self.post.refresh_from_db()
        self.assertEqual(BlogPost.objects.count(), 1)
        self.assertEqual(self.post.title, "修改后的标题")
        self.assertEqual(self.post.text, "修改后的正文")
        self.assertEqual(self.post.owner, self.author)
        self.assertEqual(self.post.date_added, original_date)

    def test_other_user_cannot_edit_and_change_is_refused(self):
        self.client.force_login(self.other)
        url = reverse("blogs:post_edit", args=[self.post.pk])

        # GET：直接 403，连编辑表单都不渲染
        get_response = self.client.get(url)
        self.assertEqual(get_response.status_code, 403)
        self.assertContains(get_response, "这篇文章不归你编辑", status_code=403)

        # POST：同样是 403，数据库里的记录必须保持不变
        post_response = self.client.post(
            url, {"title": "Kai 的篡改", "text": "不应该写进数据库"}
        )
        self.assertEqual(post_response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "原标题")
        self.assertEqual(self.post.text, "原正文")
        self.assertEqual(self.post.owner, self.author)

    def test_detail_does_not_offer_edit_button_to_other_user(self):
        self.client.force_login(self.other)
        response = self.client.get(self.post.get_absolute_url())
        self.assertFalse(response.context["can_edit"])
        self.assertNotContains(response, reverse("blogs:post_edit", args=[self.post.pk]))
        self.assertContains(response, "只有作者本人可以编辑")

    def test_edit_missing_post_returns_404(self):
        self.client.force_login(self.author)
        self.assertEqual(
            self.client.get(reverse("blogs:post_edit", args=[99999])).status_code, 404
        )


class SignupTests(TestCase):
    def test_signup_creates_user_logs_in_and_redirects_home(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "new_user",
                "password1": "a-strong-pass-2026",
                "password2": "a-strong-pass-2026",
            },
        )
        self.assertRedirects(response, reverse("blogs:home"))
        user = User.objects.get(username="new_user")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "new_user",
                "password1": "a-strong-pass-2026",
                "password2": "another-pass-2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="new_user").exists())
