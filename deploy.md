# 部署指南 — 让爸妈在外地也能访问

推荐两个方案，你选一个就行 👇

---

## 🥇 方案一：PythonAnywhere（最简单，推荐）

不需要 GitHub，直接上传代码就有固定网址。

### 1. 注册
打开 https://www.pythonanywhere.com → 点 **"Pricing & signup"**
→ 选 **"Create a Beginner account"**（免费）

### 2. 上传代码
登录后：
- 点 **Files** → 在 `/home/你的用户名/` 下
- 点 **"Upload a file"**，依次上传 `Egypt Travel` 文件夹里的所有文件
  （也可以点 "Open Bash console here" 然后用 `git clone`）

**保持文件结构：**
```
/home/你的用户名/egypt/
├── app.py              ← 模型和数据都在这个文件里，不需要 models.py
├── requirements.txt
├── Procfile
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── cairo.html
│   ├── aswan.html
│   ├── luxor.html
│   ├── redsea.html
│   └── stats.html
└── static/
    ├── css/style.css
    └── js/tracker.js
```

> ⚠️ 用 Bash console 操作更方便：
> ```bash
> git clone https://github.com/你的用户名/egypt-travel.git
> ```

### 3. 创建虚拟环境并安装依赖
点 **Bash console**，执行：
```bash
cd egypt
python3 -m venv venv
source venv/bin/activate
pip install flask flask-sqlalchemy gunicorn
```

### 4. 配置 Web 应用
- 点 **Web** 选项卡
- 点 **"Add a new web app"**
- 选 **"Manual configuration"** → Python 3.9
- 在 **Code** 部分：
  - Source code: `/home/你的用户名/egypt`
  - Working directory: `/home/你的用户名/egypt`
  - WSGI configuration file: 点它，把内容替换为：
    ```python
    import sys
    path = '/home/你的用户名/egypt'
    if path not in sys.path:
        sys.path.append(path)
    from app import app as application
    ```
- 在 **Static files** 部分：
  - URL: `/static/`
  - Path: `/home/你的用户名/egypt/static`
- 在 **Virtualenv** 部分：输入 `/home/你的用户名/egypt/venv`

### 5. 创建数据库
在 Bash console 执行：
```bash
cd egypt
python app.py
```
（运行一次后按 Ctrl+C 停止，数据库会自动创建）

### 6. 重启生效
回到 **Web** 选项卡，点绿色的 **Reload** 按钮。

### ✅ 完成！
你的网址是：**https://你的用户名.pythonanywhere.com**

- 🌐 发给爸妈：`https://你的用户名.pythonanywhere.com`
- 📊 你的统计：`https://你的用户名.pythonanywhere.com/stats`

---

## 🥇 方案二：Railway（GitHub 自动部署）

如果你有 GitHub 账号，这个方案更省事：

### 1. 上传代码到 GitHub
```bash
cd "D:/ai work directory/Egypt Travel"
git init
git add .
git commit -m "埃及旅游网站"
# 去 https://github.com/new 创建仓库后：
git remote add origin https://github.com/你的用户名/egypt-travel.git
git branch -M main
git push -u origin main
```

### 2. 在 Railway 部署
- 打开 https://railway.app/login → 用 GitHub 登录
- 点 **"New Project"** → **"Deploy from GitHub repo"**
- 选择 `egypt-travel` 仓库
- 等待 2-3 分钟自动部署完成
- 在 **Settings** → **Domains** 生成一个域名

### ✅ 完成！
Railway 会自动分配一个域名，比如 `egypt-travel.up.railway.app`
直接把链接发到微信群就行。

---

## 📊 怎么看浏览记录

不管用哪个方案，统计面板都在：
`你的网址/stats`

比如 PythonAnywhere：`https://你的用户名.pythonanywhere.com/stats`
