# GitHub Pages 发布

发布设置与步骤：

1. 在本机运行 `python3 scripts/manage.py check` 和 `python3 scripts/manage.py build`。
2. 预览确认内容与布局。
3. 在仓库 **Settings → Pages → Source** 选择 **GitHub Actions**；这是新工作流首次部署所需的设置。
4. 提交源码并 push 到 `master`（工作流也支持 `main`）。
5. Actions 中的 **Build and publish website** 安装两个 Python 依赖、运行检查、生成 `_site/`，再部署该目录。

以后修改英文主要编辑 `content/`，然后提交并 push。生成的 HTML 不提交到 Git；GitHub Actions 会自动重新生成，所以不会出现首页和论文列表忘记同步的情况。具体文件见根目录 README 的“最常用的修改”。

PR 只构建和检查，不发布。手动运行工作流也可触发发布。`requirements.txt` 固定构建依赖，Python 使用 3.12。

与上一版不同，现在只发布 `_site/`，YAML、模板、测试和本机备份不会作为网页文件上传。旧 Jekyll 模板已在本机 `../archive/before-content-refactor/` 留存；Git 历史中也保留原版本。

参考：[GitHub Pages 自定义工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)。
