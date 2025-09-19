from datetime import datetime
import math
import os
import socket
import threading
from threading import Lock, Semaphore
import time

from flask import Flask, jsonify, render_template, request
import psutil

app = Flask(__name__)


# 并发控制
MAX_CONCURRENT_CONNECTIONS = 10  # 最大并发连接数
connection_semaphore = Semaphore(MAX_CONCURRENT_CONNECTIONS)
active_connections = 0
connections_lock = Lock()

# 预生成测试数据（避免重复生成开销）
TEST_DATA = os.urandom(500 * 1024 * 1024)

# 并发控制装饰器
def concurrent_limit(f):
    def decorated(*args, **kwargs):
        global active_connections
        with connections_lock:
            if active_connections >= MAX_CONCURRENT_CONNECTIONS:
                return jsonify({'error': '服务器繁忙，请稍后再试'}), 503
            active_connections += 1
        
        try:
            with connection_semaphore:
                return f(*args, **kwargs)
        finally:
            with connections_lock:
                active_connections -= 1
    decorated.__name__ = f.__name__
    return decorated

@app.route('/speedTest/')
def index():
    """主页面"""
    return render_template('speedTest.html')

@app.route('/speedTest/latency')
@concurrent_limit
def latency_test():
    """改进的延迟测试 - 使用HTTP请求时间测量"""
    start_time = time.time()
    
    # 直接返回当前时间戳，由前端计算请求往返时间
    return jsonify({
        'timestamp': start_time,
        'server_time': time.time(),
        'type': 'http_latency'
    })

@app.route('/speedTest/tcp_ping')
@concurrent_limit
def tcp_ping():
    """TCP层ping测试 - 仅建立TCP连接并立即关闭"""
    # 这个端点不返回任何数据，只用于测量TCP连接建立时间
    return '', 204

@app.route('/speedTest/syn_ack')
@concurrent_limit
def syn_ack_test():
    """SYN-ACK测试 - 测量SYN到SYN-ACK的往返时间"""
    # 立即返回响应，测量SYN到SYN-ACK的时间
    return '', 204

@app.route('/speedTest/raw_speedtest')
@concurrent_limit
def raw_speed_test():
    """下载速度测试 - 使用预生成数据"""
    start_time = time.time()
    
    # 使用预生成的测试数据
    response = app.response_class(
        response=TEST_DATA,
        status=200,
        mimetype='application/octet-stream'
    )
    
    # 设置正确的Content-Length
    response.headers['Content-Length'] = str(len(TEST_DATA))
    # 禁用缓存
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    # 添加测速开始时间头
    response.headers['X-Test-Start-Time'] = str(start_time)
    
    return response

@app.route('/speedTest/upload_test', methods=['POST'])
@concurrent_limit
def upload_test():
    """上传速度测试 - 接收并丢弃数据"""
    start_time = time.time()
    content_length = int(request.headers.get('Content-Length', 0))
    
    # 直接丢弃上传数据，仅测量上传速度
    request.data
    
    # 返回接收到的数据大小和测试时间
    return jsonify({
        'size': content_length,
        'duration': time.time() - start_time
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)