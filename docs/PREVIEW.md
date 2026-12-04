# 预览指南

## VS Code 连着这台 devbox

1. 在 VS Code 用 **File → Open Folder** 打开 `/data/xintong/TTS-search/information/Kaylee0501.github.io`。
2. `Ctrl+Shift+P` / `Cmd+Shift+P` → **Tasks: Run Task** → **Website: Preview**。
3. 打开下方 **Ports / 端口** 面板；找不到时用命令面板搜索 **Ports: Focus on Ports View**，或 **View → Open View → Ports**。
4. **Forward a Port / 添加端口**，输入 `8765`。保留私有可见性。
5. 点击 **Open in Browser**，或复制 **Forwarded Address**。远程隧道可能分配不同的地址，以 VS Code 显示的地址为准。
6. 保存 YAML / 模板 / CSS 后刷新网页。服务会检查文件变化并自动构建；不用自己重复启动。

VS Code 版本不同，Ports 行上的内嵌浏览器入口可能叫 **Open in Preview**；也可用命令面板 **Simple Browser: Show** 打开转发地址。若内嵌浏览器无法加载，直接用外部浏览器的转发地址。

无需新建 VS Code 窗口也可启动：

```bash
python3 /data/xintong/TTS-search/information/Kaylee0501.github.io/scripts/manage.py preview
```

脚本使用现有回收者，不会启动新的连接服务。端口被其他进程占用时会报错，不会停止那个进程。停止本网站预览用 **Website: Stop Preview**，或 `python3 scripts/manage.py stop`。

## 自己电脑上的 VS Code：可选插件

- 插件：[Live Preview](https://marketplace.visualstudio.com/items?itemName=ms-vscode.live-server)
- 发布者：**Microsoft**
- 标识：`ms-vscode.live-server`

安装后先运行 **Website: Build**，打开 `_site/index.html`，再通过命令面板选择 **Live Preview: Show Preview (Internal Browser)**。它只预览生成的 HTML，不会自动编译 YAML；使用自带的 `Website: Preview` 更适合频繁改内容。

只想看一次时，也可以将完整 `_site/` 文件夹下载到自己电脑，双击 `index.html`。不要只下载一个 HTML，否则 CSS、图片和其他页面会缺失。

## 常见问题

| 现象 | 处理 |
|---|---|
| 只看到 HTML 源码 | 通过浏览器或预览入口打开；普通编辑器就是显示源码 |
| 看不到 Website 任务 | 用 Open Folder 打开项目目录，而不是只打开某个 HTML |
| 网页没变 | 保存 `content/` 后刷新；插件预览还需先 Build |
| 显示 Build failed | 检查 YAML 缩进、ID、图片路径；修正后再刷新 |
| localhost 打不开 | 远程 devbox 要先转发端口，并使用 Forwarded Address |

官方参考：[VS Code 端口转发](https://code.visualstudio.com/docs/debugtest/port-forwarding)、[Microsoft Live Preview](https://github.com/microsoft/vscode-livepreview)。
