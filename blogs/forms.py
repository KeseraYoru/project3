"""表单定义：文章表单、登录表单、注册表单。

两个文章表单复用同一个 BlogPostForm：
- 新增：BlogPostForm(request.POST)           -> 创建一条新记录
- 编辑：BlogPostForm(request.POST, instance=post) -> 更新同一条记录
表单只暴露 title 与 text；owner 由视图从当前登录用户取得，
date_added 由模型自动写入，避免用户伪造作者或发布时间。
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """新增 / 编辑文章共用的表单（标题 + 正文）。"""

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        labels = {
            "title": "文章标题",
            "text": "正文",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "input",
                    "placeholder": "给这篇文章起个标题",
                    "maxlength": "120",
                    "autocomplete": "off",
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "input textarea",
                    "placeholder": "写下你想分享的内容……\n\n换行会保留为新的段落。",
                    "rows": "14",
                }
            ),
        }
        error_messages = {
            "title": {
                "required": "请填写文章标题。",
                "max_length": "标题最多 120 个字。",
            },
            "text": {
                "required": "请填写文章正文。",
            },
        }

    def clean_title(self):
        """去掉首尾空白，并拒绝只有空格的标题。"""
        title = self.cleaned_data.get("title", "").strip()
        if not title:
            raise forms.ValidationError("标题不能只有空格。")
        return title

    def clean_text(self):
        # 浏览器提交多行文本时可能带 \r\n，统一成 \n，避免同一段落在数据库里混用换行符。
        text = self.cleaned_data.get("text", "").replace("\r\n", "\n").replace("\r", "\n").strip()
        if not text:
            raise forms.ValidationError("正文不能只有空白。")
        return text


class LoginForm(AuthenticationForm):
    """登录表单：沿用 Django 的认证逻辑，只调整中文标签与输入框样式。"""

    username = forms.CharField(
        label="用户名",
        widget=forms.TextInput(
            attrs={"class": "input", "placeholder": "请输入用户名", "autofocus": True}
        ),
    )
    password = forms.CharField(
        label="密码",
        widget=forms.PasswordInput(
            attrs={"class": "input", "placeholder": "请输入密码"}
        ),
    )
    error_messages = {
        "invalid_login": "用户名或密码不正确，请重新输入。",
        "inactive": "这个账号已被停用。",
    }


class SignupForm(UserCreationForm):
    """注册新账号：帮助访客在本地演示时快速创建第二个普通用户。"""

    username = forms.CharField(
        label="用户名",
        max_length=150,
        help_text="150 个字符以内，可使用字母、数字和 @/./+/-/_ 。",
        widget=forms.TextInput(
            attrs={"class": "input", "placeholder": "例如 kai", "autofocus": True}
        ),
    )
    password1 = forms.CharField(
        label="密码",
        widget=forms.PasswordInput(attrs={"class": "input", "placeholder": "至少 8 位，不要太简单"}),
        help_text="不能和用户名太相似，也不能是纯数字。",
    )
    password2 = forms.CharField(
        label="确认密码",
        widget=forms.PasswordInput(attrs={"class": "input", "placeholder": "再输入一次密码"}),
        help_text="两次输入的密码必须一致。",
    )

    class Meta:
        model = User
        fields = ("username", "password1", "password2")
