# 旅行社管理系统

这是一个基于 Flask + MySQL 的旅行社团队管理系统。

## 本地运行

1. 安装依赖：

   ```bash
   pip install -r requirements.txt
   ```

2. 创建 MySQL 数据库并导入初始化脚本：

   ```bash
   mysql -u root -p < "数据库定义+初始数据.txt"
   ```

3. 配置环境变量：

   ```bash
   set DB_HOST=localhost
   set DB_PORT=3306
   set DB_USER=root
   set DB_PASSWORD=你的数据库密码
   set DB_NAME=travel
   set SECRET_KEY=请改成一串随机字符串
   ```

4. 启动：

   ```bash
   python app.py
   ```

浏览器打开 `http://localhost:5000`。

## 部署到公网

这个项目是动态后端应用，不能只靠 GitHub Pages 发布。推荐把代码放到 GitHub 仓库，再使用 Render、Railway、Fly.io 等平台部署 Flask 服务，并连接云 MySQL 数据库。

部署时需要设置这些环境变量：

| 变量名 | 说明 |
| --- | --- |
| `DB_HOST` | 云 MySQL 主机地址 |
| `DB_PORT` | MySQL 端口，通常是 `3306` |
| `DB_USER` | 数据库用户名 |
| `DB_PASSWORD` | 数据库密码 |
| `DB_NAME` | 数据库名，默认 `travel` |
| `SECRET_KEY` | Flask 会话密钥 |

生产启动命令：

```bash
gunicorn app:app
```

健康检查地址：

```text
/healthz
```

## 默认账号

| 用户名 | 密码 | 角色 |
| --- | --- | --- |
| `admin` | `123456` | 管理员 |
| `sale01` | `123456` | 销售 |
| `plan01` | `123456` | 计调 |
| `finance01` | `123456` | 财务 |
| `guide01` | `123456` | 导游 |
