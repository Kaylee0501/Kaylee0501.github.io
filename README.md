# Xintong Li · 个人主页

**从这里开始。以后只维护这个项目，日常更新主要修改 `content/`。**

网站使用 **YAML 内容 + Jinja2 模板 + CSS**，由 Python 生成普通 HTML。没有前端框架、数据库或运行时 API。浏览者不需要 JavaScript。

## 文件总览

```text
Kaylee0501.github.io/
├── README.md                 ← 使用与修改入口
├── content/                  ← 日常编辑内容
│   ├── site.yaml             ← 总配置：精选论文顺序、News 数量、导航、首页栏目
│   ├── profile.yaml          ← 简介、联系信息、头像、求职说明
│   ├── publications.yaml     ← 所有论文；首页和完整列表共用这一份
│   ├── news.yaml             ← 新闻，最新的放最前
│   ├── experience.yaml       ← Research Experience 和 mentors
│   ├── honors.yaml           ← 奖项
│   ├── service.yaml          ← 审稿服务
│   ├── personal.yaml         ← 个人兴趣
│   └── README.md             ← 内容字段说明、可复制的新增示例
├── templates/
│   ├── base.html             ← 全站共同结构
│   ├── pages/                ← 首页、论文页、个人页
│   ├── sections/             ← 简介、News、论文、经历、奖项栏目
│   └── components/           ← 导航、页脚、复用的论文组件
├── assets/
│   ├── css/site.css          ← 字体、颜色、间距、手机适配
│   ├── images/portrait.jpg   ← 头像
│   ├── images/publications/  ← 每篇论文配图
│   └── documents/            ← CV
├── static/                   ← 原样复制的文件，兼容旧下载链接
├── scripts/                  ← 构建、预览、devbox 安全入口
├── tests/                    ← 内容同步、生成与链接检查
├── docs/                     ← 预览、发布、图片来源说明
├── .vscode/                  ← VS Code 一键任务
├── .github/workflows/        ← GitHub Pages 自动构建配置
└── _site/                    ← 自动生成的网页；不要手改，不提交 Git
```

## 怎么在 VS Code 看网页

**单击 HTML 文件看到的是源码，这是正常的。** 打开本项目文件夹，使用预览服务：

1. 用 **File → Open Folder** 打开 `information/Kaylee0501.github.io`，这样项目里的任务才会出现在命令面板。
2. `Ctrl+Shift+P`（Mac：`Cmd+Shift+P`）→ **Tasks: Run Task** → **Website: Preview**。
3. 在 VS Code 的 **Ports / 端口** 面板添加 `8765`。
4. 点击这一行的 **Open in Browser** 图标，或复制 **Forwarded Address** 到浏览器。也可打开 VS Code 的内嵌浏览器。
5. 保存 `content/` 中的修改，刷新网页即可；预览服务会先重新生成页面。

此 devbox 上任务通过现有 `reaperd` 托管，启动任务会退出，不需要把持续运行的程序挂在 VS Code 终端。停止时运行 **Website: Stop Preview**。

也可以从任意终端启动同一个安全入口：

```bash
python3 /data/xintong/TTS-search/information/Kaylee0501.github.io/scripts/manage.py preview
```

**不需要安装预览插件。** 如果把项目下载到自己的电脑，可以安装 Microsoft 的 [Live Preview](https://marketplace.visualstudio.com/items?itemName=ms-vscode.live-server)，构建后打开 `_site/index.html`，运行 **Live Preview: Show Preview (Internal Browser)**。注意：这个插件不会把 YAML 编译成 HTML，内容修改后仍需运行构建任务。此 devbox 优先使用上面的托管入口。

更完整的说明：[预览指南](docs/PREVIEW.md)。

## 最常用的修改

以后只改英文内容时，主要用下面这张表。保存后刷新预览；确认无误再提交到 GitHub。

| 想修改什么 | 编辑哪里 |
|---|---|
| 添加论文、修改作者/会议/链接 | [`content/publications.yaml`](content/publications.yaml) |
| 选择首页论文、调整顺序 | [`content/site.yaml`](content/site.yaml) 的 `selected_publications` |
| 添加 News | [`content/news.yaml`](content/news.yaml)，把新条目放最前 |
| 调整首页显示几条 News | `content/site.yaml` 的 `news_limit` |
| 修改 About me、研究方向、合作邀请、求职句和邮箱 | [`content/profile.yaml`](content/profile.yaml) |
| 修改实习经历和导师 | [`content/experience.yaml`](content/experience.yaml) |
| 更新奖项或审稿服务 | `content/honors.yaml` / `content/service.yaml` |
| 换头像 / CV | 替换 `assets/images/portrait.jpg` / `assets/documents/CV_Xintong_Li.pdf` |
| 改颜色、字号和间距 | [`assets/css/site.css`](assets/css/site.css) |
| 改页面布局 | `templates/`，内容不用重新抄一份 |

**添加论文只需要录入一次。** `publications.yaml` 保存完整信息；`site.yaml` 只是引用论文 ID。首页、完整列表以及旧 URL 的兼容页面都会一起更新。

示例和字段解释：[内容维护说明](content/README.md)。

## 构建和检查

在本 devbox 使用安全入口，它会自动进入回收者并做前后进程检查：

```bash
python3 scripts/manage.py build
python3 scripts/manage.py check
python3 scripts/manage.py preview
python3 scripts/manage.py stop
```

也可以用 VS Code 的 **Website: Build / Check / Preview / Stop Preview** 任务。

自己的电脑首次使用，需要 Python 3.10+：

```bash
python -m pip install -r requirements.txt
python scripts/manage.py build
python scripts/manage.py preview
```

本地浏览 `http://127.0.0.1:8765/`，用 `Ctrl+C` 停止。生成后的 `_site/index.html` 也可以直接双击打开。

构建会检查重复 ID、精选论文的缺失字段、图片/CV/站内链接。内容有错时保留上一次成功生成的网页。

## 发布和旧文件

发布使用 GitHub Actions 构建 `_site/`。GitHub 仓库 **Settings → Pages → Source** 需要选择 **GitHub Actions**。之后更新内容并 push 就会自动生成和发布，不用手工同步多个 HTML 文件。详见 [发布说明](docs/DEPLOYMENT.md)。

旧的主要 URL `/publications/`、`/personal/`、`/about/`、`/about.html`、`/files/CV_Xintong_Li.pdf` 会自动生成兼容文件。

本机重构前的文件完整保存在 `../archive/before-content-refactor/`。旁边的 `../kaylee-website-preview.html` 只是方便打开的生成预览，不是编辑源文件。

### 左侧个人资料栏

姓名、照片、学校和联系方式仍在 `content/profile.yaml` 统一维护。侧栏组件是 `templates/components/profile.html`，由 `templates/base.html` 在所有页面共用；`templates/sections/intro.html` 只负责首页简介。桌面端侧栏随滚动保持可见，900px 及以下改为顶部普通布局。尺寸和断点在 `assets/css/site.css` 的布局部分调整。
