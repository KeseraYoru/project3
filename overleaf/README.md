# 实验报告源码（Overleaf / XeLaTeX）

本目录是项目三实验报告的 LaTeX 源码，基于深圳大学实验报告模板（SZU Experiment Report Template，原作者 Chao Fan、Kewei Ou）填写完成。

- 主文件：`main.tex`（项目三：基于 Django 的个人博客）
- 图片：`figs/home.png`、`figs/edit_saved.png`、`figs/denied.png`（均由 `docs/screenshots/` 的真实运行截图裁剪）
- 编译产物：仓库根目录 `report.pdf`（共 5 页：封面、3 页正文、批阅页）

## 在 Overleaf 上使用

1. 新建 Overleaf 项目，上传本目录的 `main.tex` 与 `figs/` 文件夹（或直接上传整个 `overleaf` 目录）。
2. 在 Menu → Compiler 选择 **XeLaTeX**。
3. 重新编译即可得到 PDF。

`main.tex` 优先使用 Overleaf 自带的 `Noto Serif CJK SC` 字体；本地没有该字体时会自动退回 macOS 的 `Songti SC`，两种环境都能编译。正文已控制在 5 页以内（含封面与批阅页）。

## 模板信息

- 模板仓库：https://github.com/ChaoFan996/Experiment-Report-Template-SZU
- 联系人：Chao Fan（chaofan996@szu.edu.cn）、Ting Shu（tingshu@szu.edu.cn）、Kewei Ou（2510673021@mails.szu.edu.cn）
