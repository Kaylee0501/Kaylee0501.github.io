# 内容维护：改哪个文件、怎么添加

`site.yaml` 是首页的汇总配置；其余文件按内容类型分类。YAML 用空格缩进，不要用 Tab。所有日期建议加引号。

## 添加论文

在 `publications.yaml` 中添加一条。完整论文页按 `year` 从新到旧分组，同年按文件内顺序排列。可复制已有条目，再替换相应字段：

```yaml
- id: my-new-paper
  title: "Your paper title"
  year: 2027
  venue: "arXiv"
  badge: ""                    # 可选，如 Oral / Spotlight / Poster
  authors: "Xintong Li, Author Two, Author Three"
  links:
    - label: Paper
      url: "https://arxiv.org/abs/YOUR_PAPER_ID"
    - label: Code
      url: "https://github.com/YOUR_ACCOUNT/YOUR_REPO"
  image: assets/images/publications/my-new-paper.png
  image_alt: "A short description of the method diagram"
  summary: "One sentence describing the contribution."
```

- `id` 必须唯一，使用小写字母、数字和连字符；不要随意更改已有 ID。
- 自己的名字会自动加粗；共同一作用 `Xintong Li*` 表示。
- `links` 可以只有 Paper，也可以加 Code / Dataset / Project 等；没有公开链接的 manuscript 写 `links: []`。
- 首页论文必须有 `summary`；没有公开配图的 manuscript 可以省略 `image` 和 `image_alt`，以纯文字展示。
- 不放首页的论文可以不填写 `image`、`image_alt`、`summary`。
- 示例中的链接是占位符，发布前必须换成实际链接。

有配图时把图片放入 `assets/images/publications/`。要让论文出现在首页，在 `site.yaml` 中加入它的 ID：

```yaml
selected_publications:
  - my-new-paper
  - patr
  - swap
  - misp-dpo
  - toward
  - commit
```

这个列表就是首页展示顺序；从列表移除 ID 只会取消首页精选，完整论文页仍然保留。

## 添加 News

把新条目加在 `news.yaml` 最前面：

```yaml
- date: "2027-01"
  label: Jan 2027
  text_html: >-
    Our paper <a href="https://example.com/paper">Paper title</a>
    has been accepted at <strong>Conference name</strong>.
```

`site.yaml` 的 `news_limit: 5` 控制首页显示前 5 条。旧消息可以留在文件末尾，不会自动撑长首页。

## 简介与求职说明

`profile.yaml` 中：

- `bio_html`：每项是一段简介，可使用 `<a>` 和 `<strong>`。
- `opportunity.enabled: true`：显示求职提示；改成 `false` 隐藏。
- `links`：Email、Scholar、GitHub、LinkedIn 等入口。
- 每个联系链接的 `icon` 可填 `mail`、`scholar`、`github`、`linkedin`、`x`；未填写时显示通用链接图标。
- `portrait` / `cv`：资源路径。用同名文件替换图片或 PDF 时不用改配置。

只有名称以 `_html` 结尾的内容会作为 HTML 显示。标题、作者、描述等普通字段会自动转义，不需要写 HTML。

## 经历、导师和奖项

`experience.yaml` 中每段经历包含 `organization`、`role`、`dates`、`description` 和 `mentors`：

```yaml
mentors:
  - name: Mentor Name
    url: "https://example.com/"
  - name: Another Mentor
    url: ""                    # 没有主页时只显示名字
```

`honors.yaml` 每项只有 `name` 和 `dates`；`service.yaml` 中修改 `description`。

## 改首页栏目顺序

`site.yaml` 的 `home_sections` 当前是：

```yaml
home_sections:
  - news
  - publications
  - experience
  - honors-service
```

简介始终在最前面；移动这些名称就能调整后续栏目。要新增一种栏目，需要在 `templates/sections/` 添加模板，并在 `scripts/build.py` 的 `HOME_SECTIONS` 登记名称，然后把名称加入该列表。

## 保存后怎么看到变化

预览服务运行时：**保存 → 刷新浏览器**。未开服务时：运行 **Website: Build**，再打开 `_site/index.html`。

不要直接修改 `_site/`，下一次生成会覆盖它。不要手工同步首页、完整论文页和旧 URL 页面。
