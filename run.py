#!/usr/bin/env python3
"""
内网测速应用启动脚本
运行命令: python run.py
"""

from app import app

if __name__ == '__main__':
    print("启动网络测速服务...")
    print("服务地址: http://0.0.0.0:5000")
    print("按 Ctrl+C 停止服务")
    app.run(host='0.0.0.0', port=5000, debug=True)