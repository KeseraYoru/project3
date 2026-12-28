# 项目三 · 基于 Django 的个人博客（Protected Blog）

Python 程序设计课程项目三：用 Django 搭一个**访客可以公开阅读、作者可以发文与改文、但不能修改别人文章**的个人博客。

- 项目包：`Blog`　应用：`blogs`　模型：`BlogPost`（`title` / `text` / `date_added` / `owner`）
- 课程：Python 程序设计　指导教师：舒婷
- 作者：李采阳（2025681061）· 深圳大学人工智能学院
- 实验报告：[`report.pdf`](report.pdf)（Overleaf 源码在 [`overleaf/`](overleaf/)）

<img src="docs/screenshots/13-home-guest-final.png" alt="博客首页（访客视角）" width="820">

## 功能与作业要求对照

| 作业要求 | 实现位置 | 说明 |
| --- | --- | --- |
| 首页介绍作者、按日期列出全部文章 | `blogs/views.py` `home` + `blogs/templates/blogs/home.html` | 首页公开，无需登录；文章按 `-date_added` 倒序，显示标题、日期、作者、摘要与“阅读全文” |
| 初始两篇文章 | Django admin + `seed_demo` 命令 | 在 `/admin/` 用超级用户录入两篇短文；`seed_demo` 可在新环境一键复现同样数据 |
| 文章模型 `BlogPost` | `blogs/models.py` | `title`、`text`、`date_added`（`auto_now_add=True`）、`owner`（外键到 `auth.User`，`on_delete=CASCADE`） |
| 新增文章表单 | `blogs/forms.py` `BlogPostForm` + `post_create` | 只填标题、正文；保存时 `post.owner = request.user`，作者不可伪造，新增后文章数 +1 |
| 编辑文章表单 | 复用 `BlogPostForm(instance=post)` + `post_edit` | 打开时载入原标题与正文；保存时只更新**同一条记录**，不新增，`date_added` 不变 |
| 访客能读，但新增 / 编辑需登录 | `@login_required` | 未登录访问 `/posts/new/` 或编辑页会 302 到 `/accounts/login/?next=...` |
| 作者能改自己的文章 | `post_edit` 所有权检查 | 当前登录用户 == `post.owner` 才渲染并处理表单 |
| 其他账号不能改别人的文章 | `post_edit` 返回 403 | 在绑定/校验编辑表单**之前**先比对 `post.owner_id` 与 `request.user.id`，不一致立即返回 403，数据库不变 |
| 依赖与本地运行说明 | `requirements.txt`、本 README | 见下方 Quick Start |

额外实现：登录 / 退出 / 注册页面、写作字数统计、中文表单校验提示、响应式页面、18 个自动化测试。

## Quick Start

环境要求：Python 3.10+（本地用 3.13.12 验证），依赖见 `requirements.txt`（Django 5.2.20）。数据库使用 SQLite，不需要额外服务。

```bash
# 1. 进入项目根目录，创建并激活虚拟环境
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 2. 安装依赖
python -m pip install -r requirements.txt

# 3. 建表
python manage.py migrate

# 4. 准备演示数据（两个账号 + 两篇初始文章，可重复执行）
python manage.py seed_demo

# 5. 启动开发服务器
python manage.py runserver
```

打开 <http://127.0.0.1:8000/> 即可看到首页；后台管理在 <http://127.0.0.1:8000/admin/>。

> `db.sqlite3` 不提交到仓库（见 `.gitignore`）。第一次运行必须执行 `migrate` 和 `seed_demo`，或按下一节手动在 admin 创建账号和文章。

### 手动按作业要求准备（不用 seed_demo 时）

1. `python manage.py migrate`
2. `python manage.py createsuperuser`，按提示创建超级用户（示例用户名 `li_caiyang`，可把 First name 填成 `李采阳`）。
3. 登录 `/admin/`，在“认证和授权 → 用户”中再建一个普通用户 `kai`（用于权限演示）。
4. 在“BLOGS → 博客文章 → 增加”中录入两篇文章，作者（owner）选择 `li_caiyang`，保存即可；`date_added` 自动记录。

## 演示账号（本地演示用）

`seed_demo` 会创建下面两个账号，密码相同：

| 用户名 | 显示名 | 角色 | 用途 |
| --- | --- | --- | --- |
| `li_caiyang` | 李采阳 | 超级用户 / 作者 | 拥有初始两篇文章；可进入 admin |
| `kai` | 陈凯 | 普通用户 | 另一个已登录账号，用来验证“不能改别人的文章” |

**密码：`BlogDemo2026!`**

> 这两个账号只是本地课程演示数据，不要用于任何公网部署；公网部署前请更换 `DJANGO_SECRET_KEY`、关闭 `DEBUG` 并修改演示密码。

## 验收路径（与实验报告证据对应）

| 谁 | 做了什么 | 预期结果 | 截图 |
| --- | --- | --- | --- |
| 未登录访客 | 打开 `/` | 200，看到作者介绍和按日期排列的全部文章 | `docs/screenshots/01-home-guest.png`、`13-home-guest-final.png` |
| 未登录访客 | 打开 `/posts/1/` | 200，可读全文，页面不出现“编辑”按钮 | `docs/screenshots/02-post-detail-guest.png` |
| 未登录访客 | 访问 `/posts/new/` | 302 跳转到登录页，提示“请先登录，再继续刚才的操作” | `docs/screenshots/03-guest-redirected-to-login.png` |
| `li_caiyang` | 登录后打开 `/posts/new/`，填写并发布 | 新增第 3 篇文章，owner 为 `li_caiyang`，成功提示“文章已发布” | `docs/screenshots/06-author-new-post-filled.png`、`07-author-created-post.png` |
| `li_caiyang` | 打开 `/posts/3/edit/`，把标题改为“把权限检查写在服务器端”并保存 | 仍是同一篇文章（总数仍为 3），详情页显示新标题和“修改已保存” | `docs/screenshots/08-author-edit-form-prefilled.png`、`10-author-edit-saved.png` |
| `kai` | 登录后直接访问 `/posts/3/edit/` | 服务器返回 **403**，页面写明“这篇文章不归你编辑”，数据库内容不变 | `docs/screenshots/12-other-user-403.png` |
| `li_caiyang` | 在 admin 的博客文章列表 | 可以看到文章、作者与发布时间 | `docs/screenshots/14-admin-post-list.png` |

对应的 HTTP 状态与响应头记录在 [`docs/verification.txt`](docs/verification.txt)。

## 测试

```bash
python manage.py test
```

当前共 **18 个测试**，覆盖：模型字段与默认排序、访客公开阅读、访客访问新增 / 编辑的重定向、登录用户发文与 owner 赋值、空表单校验、作者编辑预填与“更新而非新增”、非作者 GET / POST 均 403 且数据库不改、非作者详情页不显示编辑入口、注册流程等。完整输出见 [`docs/test-output.txt`](docs/test-output.txt)。

## 项目结构

```text
.
├── Blog/                         # Django 项目配置
│   ├── settings.py               # SQLite、zh-hans、Asia/Shanghai、登录跳转配置
│   └── urls.py                   # /admin/、/accounts/、博客路由入口
├── blogs/                        # 博客应用
│   ├── models.py                 # BlogPost：title / text / date_added / owner
│   ├── forms.py                  # BlogPostForm、LoginForm、SignupForm
│   ├── views.py                  # home、post_detail、post_create、post_edit、signup
│   ├── urls.py
│   ├── admin.py                  # 注册 BlogPost，列表显示标题 / 作者 / 发布时间
│   ├── migrations/0001_initial.py
│   ├── management/commands/seed_demo.py
│   ├── templates/blogs/          # base、home、post_detail、post_form、login、signup、403、404
│   ├── static/blogs/css/style.css
│   └── tests.py                  # 18 个自动化测试
├── docs/
│   ├── screenshots/              # 运行证据截图（见上表）
│   ├── verification.txt          # 各角色请求的 HTTP 状态记录
│   └── test-output.txt           # python manage.py test 的完整输出
├── overleaf/                     # 实验报告 LaTeX 源码（XeLaTeX，SZU 模板）
│   ├── main.tex
│   ├── figs/
│   └── README.md
├── manage.py
├── requirements.txt
├── report.pdf                    # 实验报告 PDF（由 overleaf/main.tex 编译）
└── README.md
```

## 关键实现说明

**1. 一条文章就是一条 `BlogPost` 记录。** `date_added = models.DateTimeField(auto_now_add=True)` 只在首次保存时写入；`owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_posts")` 把文章关联到作者。`Meta.ordering = ["-date_added"]` 让首页和后台默认按时间倒序。

**2. 新增与编辑共用同一个 `ModelForm`，区别只在是否传 `instance`。** 新增时 `BlogPostForm(request.POST)` 再 `save(commit=False)` 补上 `owner=request.user`；编辑时 `BlogPostForm(request.POST, instance=post)`，`save()` 更新同一条记录。表单只暴露 `title` 与 `text`，所以客户端即使伪造 `owner` / `date_added` 字段也不会生效。

**3. 权限检查写在服务器端，且在表单处理之前。** `post_edit` 先用 `get_object_or_404` 取出文章，然后立刻比较 `post.owner_id != request.user.id`，不是作者就 `return render(..., "blogs/403.html", status=403)`。详情页只对作者显示“编辑这篇文章”按钮，但这只是体验优化；即使 `kai` 直接输入 `/posts/3/edit/` 或伪造 POST 请求，也会被 403 拒绝（测试 `test_other_user_cannot_edit_and_change_is_refused` 覆盖了 GET 与 POST）。

**4. 登录保护使用 Django 内置认证系统。** `@login_required` 在未登录时重定向到登录页并带上 `next` 参数；登录表单、退出（POST，防 CSRF）、注册都复用 Django 的 `LoginView`、`LogoutView`、`UserCreationForm`，只替换了中文文案与样式。

**5. 页面样式与交互。** 全部样式在 `blogs/static/blogs/css/style.css`，无外部 CDN 依赖，离线也能正常显示；写作页有实时字数统计（纯前端辅助，不替代服务器校验）。

## 实验报告（Overleaf / PDF）

报告源码在 `overleaf/main.tex`，基于深圳大学实验报告模板（XeLaTeX）。已填好的直接版是根目录 `report.pdf`。若要在 Overleaf 修改：

1. 把 `overleaf/` 目录内容上传到 Overleaf 新项目（或直接拖入 `main.tex` 与 `figs/`）。
2. Compiler 选择 **XeLaTeX**。
3. 编译即可得到 PDF；正文控制在 5 页以内。

报告包含：实验目标、页面与数据关系、关键实现与权限流程、测试结果、四组运行截图证据（首页公开文章、作者保存修改、他人尝试修改被 403 拒绝）以及个人总结与改进方向。

## 已知边界

- 当前配置面向本地开发（`DEBUG` 默认开启、SQLite、演示账号公开在 README）。若要公网部署，需要设置 `DJANGO_DEBUG=0` 与 `DJANGO_SECRET_KEY`，配置 `ALLOWED_HOSTS`、HTTPS、`collectstatic`，并替换为生产数据库。
- 不包含图片上传、评论、文章标签/搜索与密码找回；这些不作为项目三的必做要求。
- 编辑权限严格按照“只有作者本人”执行：即使是超级用户，在站内编辑视图修改他人文章也会得到 403；超级用户仍可通过 Django admin 管理全部数据。
