<p align="center">
  <img src="assets/app-icon.png" alt="Orbit Reader" width="128" height="128">
</p>

# Orbit Reader

一个简洁的桌面 RSS 阅读器，基于 Flask、SQLite 和 PyWebView 构建。

## 功能

- 添加、编辑、删除 RSS/Atom 订阅源
- 自动定时抓取文章
- 文章分页、已读、收藏和清理
- OPML 导入导出
- RSS 内容清洗，降低 XSS 风险
- 首次启动内置阮一峰的网络日志订阅源

## 本地运行

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

然后打开：

```text
http://127.0.0.1:5000
```

## 打包桌面应用

```powershell
.\build_desktop.ps1
```

如果依赖已经安装完成：

```powershell
.\build_desktop.ps1 -SkipInstall
```

打包结果位于：

```text
dist\OrbitReader\OrbitReader.exe
```

## 数据存储

开发模式数据库：

```text
rssreader.db
```

桌面应用数据库：

```text
%APPDATA%\OrbitReader\rssreader.db
```

数据库文件不会提交到 GitHub，首次运行会自动创建。
