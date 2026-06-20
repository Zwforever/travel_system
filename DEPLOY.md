# 部署指南：让项目变成公网可访问网页

GitHub 仓库只负责保存代码。因为本项目使用 Flask + MySQL，是动态网站，不能直接部署到 GitHub Pages。GitHub Pages 主要用于静态 HTML/CSS/JavaScript 页面，不运行 Python 后端和 MySQL。

推荐方案：

- GitHub：保存项目代码
- Render：运行 Flask 网站
- 云 MySQL：保存数据库，例如 Railway MySQL、Aiven MySQL、PlanetScale 或其他 MySQL 服务

## 1. 推送代码到 GitHub

如果当前目录还没有 Git 仓库：

```bash
git init
git branch -M main
git remote add origin https://github.com/Zwforever/travel_system.git
git add .
git commit -m "Prepare Flask app for deployment"
git push -u origin main
```

如果仓库已经初始化过：

```bash
git add .
git commit -m "Prepare Flask app for deployment"
git push
```

## 2. 创建云 MySQL

创建一个公网可访问的 MySQL 数据库，并记录：

- host
- port
- database
- username
- password

然后把 `数据库定义+初始数据.txt` 导入这个云数据库。可以用 MySQL Workbench、Navicat、DBeaver，或者命令行：

```bash
mysql -h 数据库HOST -P 3306 -u 用户名 -p 数据库名 < "数据库定义+初始数据.txt"
```

注意：如果云数据库已经提前创建好数据库，初始化脚本里的 `DROP DATABASE` / `CREATE DATABASE` / `USE travel` 可能需要按云服务要求调整。

## 3. 在 Render 创建 Web Service

1. 打开 Render，新建 `Web Service`
2. 连接 GitHub 仓库 `Zwforever/travel_system`
3. 选择 Python 环境
4. Build Command：

   ```bash
   pip install -r requirements.txt
   ```

5. Start Command：

   ```bash
   gunicorn app:app
   ```

6. Health Check Path：

   ```text
   /healthz
   ```

## 4. 设置环境变量

在 Render 的 Environment 页面添加：

| Key | Value |
| --- | --- |
| `DB_HOST` | 云 MySQL 主机地址 |
| `DB_PORT` | `3306` |
| `DB_USER` | 云数据库用户名 |
| `DB_PASSWORD` | 云数据库密码 |
| `DB_NAME` | `travel` 或你的数据库名 |
| `SECRET_KEY` | 随机长字符串 |

## 5. 访问网站

部署成功后，Render 会提供一个类似下面的网址：

```text
https://travel-system-xxxx.onrender.com
```

这个网址就是任何人都可以访问的公网网页。

## 重要提醒

- 不要把真实数据库密码提交到 GitHub。
- 如果仓库曾经提交过旧版 `app.py`，里面包含过数据库密码，建议立刻修改本地和云数据库密码。
- 免费部署平台可能会休眠，首次打开会慢一些；需要长期稳定访问可升级付费实例。
