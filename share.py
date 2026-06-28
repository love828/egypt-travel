#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
埃及旅游网站 - 分享工具
通过 Ngrok 创建公网隧道，让异地的爸妈也能打开网页
"""

import os
import sys
import subprocess
import time
import threading
import webbrowser
import json
import re

# Ngrok 配置路径（Windows）
NGROK_CONFIG_DIRS = [
    os.path.expanduser('~/.ngrok2'),
    os.path.expanduser('~\\AppData\\Local\\ngrok'),
]


def get_ngrok_auth_token():
    """获取或配置 ngrok authtoken"""
    # 检查是否已有 token 配置
    for config_dir in NGROK_CONFIG_DIRS:
        config_file = os.path.join(config_dir, 'ngrok.yml')
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                if 'authtoken' in f.read():
                    return True  # 已配置

    print('=' * 55)
    print('  🌐 第一次使用需要配置 Ngrok 密钥')
    print('=' * 55)
    print()
    print('  请按以下步骤操作（免费，只需1分钟）：')
    print()
    print('  1️⃣ 打开 https://dashboard.ngrok.com/signup')
    print('     用邮箱注册一个免费账号')
    print()
    print('  2️⃣ 登录后打开：')
    print('     https://dashboard.ngrok.com/get-started/your-authtoken')
    print()
    print('  3️⃣ 复制你的 Authtoken')
    print('     （一串字符，类似 2aBcDeF...12345）')
    print()
    token = input('  📝 请粘贴你的 Authtoken 然后回车: ').strip()

    if not token:
        print('  ❌ 未输入 token，无法创建公网链接')
        return False

    # 自动配置
    result = os.system(f'ngrok config add-authtoken {token}')
    if result == 0:
        print('  ✅ 配置成功！')
        return True
    else:
        print('  ⚠️ 自动配置失败，尝试手动配置...')
        # 手动创建配置文件
        for config_dir in NGROK_CONFIG_DIRS:
            os.makedirs(config_dir, exist_ok=True)
            config_file = os.path.join(config_dir, 'ngrok.yml')
            if not os.path.exists(config_file):
                with open(config_file, 'w') as f:
                    f.write(f'version: "2"\nauthtoken: {token}\n')
                print(f'  ✅ 已写入配置文件: {config_file}')
                return True
        return False


def start_flask():
    """启动 Flask 应用"""
    print('  🚀 启动网站...')
    app_dir = os.path.dirname(os.path.abspath(__file__))
    proc = subprocess.Popen(
        [sys.executable, 'app.py'],
        cwd=app_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # 等待启动
    time.sleep(3)
    # 检查是否启动成功
    import urllib.request
    try:
        urllib.request.urlopen('http://127.0.0.1:5001/', timeout=3)
        print('  ✅ 网站启动成功！(端口 5001)')
        return proc
    except Exception:
        print('  ⚠️ 网站启动中，继续等待...')
        time.sleep(2)
        return proc


def get_ngrok_url():
    """从 ngrok API 获取公网 URL"""
    import urllib.request
    max_retries = 10
    for i in range(max_retries):
        try:
            resp = urllib.request.urlopen('http://127.0.0.1:4040/api/tunnels', timeout=3)
            data = json.loads(resp.read())
            tunnels = data.get('tunnels', [])
            for t in tunnels:
                if t.get('proto') == 'https':
                    return t['public_url']
            # 没有 https 就用 http
            for t in tunnels:
                if t.get('proto') == 'http':
                    return t['public_url']
        except Exception:
            pass
        time.sleep(1)
    return None


def main():
    print()
    print('=' * 55)
    print('   🇪🇬 埃及旅游网站 - 分享给爸妈')
    print('=' * 55)
    print()

    # 1. 配置 ngrok
    if not get_ngrok_auth_token():
        input('\n  按回车键退出...')
        return

    # 2. 启动 Flask
    flask_proc = start_flask()

    # 3. 启动 ngrok 隧道
    print('  🔗 正在建立公网隧道...')
    ngrok_proc = subprocess.Popen(
        ['ngrok', 'http', '5001', '--log=stdout'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 4. 获取公网 URL
    print('  ⏳ 等待隧道建立...')
    public_url = get_ngrok_url()

    print()
    print('=' * 55)
    print('   ✅ 分享成功！')
    print('=' * 55)
    print()

    if public_url:
        print(f'  🌐 把这个链接发给爸妈 👇')
        print()
        print(f'     {public_url}')
        print()
        print(f'  📊 你的统计面板 👇')
        print()
        print(f'     http://127.0.0.1:5001/stats')
        print()
        # 打开统计面板
        webbrowser.open('http://127.0.0.1:5001/stats')
    else:
        print('  ⚠️ 暂时没获取到公网链接')
        print('  请打开新终端运行: ngrok http 5001')
        print('  然后把 Forwarding 地址发给爸妈')
        print()

    print('  💡 关闭本窗口 = 停止服务')
    print('  🔥 警告：关掉后爸妈那边就打不开了')
    print()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print('\n  正在关闭服务...')
        ngrok_proc.terminate()
        flask_proc.terminate()
        print('  已关闭。拜拜 👋')


if __name__ == '__main__':
    main()
