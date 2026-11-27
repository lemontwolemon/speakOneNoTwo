#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask 应用主文件
"""

import os
import logging
from flask import Flask, jsonify
from config import config
from routes.api_routes import api_bp
from utils.response_utils import response_utils

def create_app(config_name=None):
    """
    应用工厂函数
    
    Args:
        config_name: 配置名称 (development, production, testing)
    
    Returns:
        Flask 应用实例
    """
    # 创建 Flask 应用
    app = Flask(__name__)
    
    # 获取配置名称
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 配置日志
    logging.basicConfig(
        level=getattr(logging, app.config['LOG_LEVEL']),
        format=app.config['LOG_FORMAT']
    )
    
    # 注册蓝图
    app.register_blueprint(api_bp)
    
    # 注册根路由
    @app.route('/')
    def index():
        return response_utils.success(
            data={
                'message': 'Welcome to Speak One No Two API',
                'version': '1.0.0',
                'endpoints': {
                    'users': '/api/users'
                }
            },
            message="API 服务运行正常"
        )
    
    
    # 404 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return response_utils.not_found("请求的资源不存在")
    
    # 500 错误处理
    @app.errorhandler(500)
    def internal_error(error):
        return response_utils.server_error("服务器内部错误")
    
    # 405 错误处理
    @app.errorhandler(405)
    def method_not_allowed(error):
        return response_utils.error("请求方法不被允许", status_code=405)
    
    return app

# 创建应用实例
app = create_app()

if __name__ == '__main__':
    # 获取配置
    host = app.config['HOST']
    port = app.config['PORT']
    debug = app.config['DEBUG']
    
    print(f"🚀 启动 Speak One No Two API 服务")
    print(f"📍 服务地址: http://{host}:{port}")
    print(f"🔧 调试模式: {'开启' if debug else '关闭'}")
    print(f"📚 API 文档: http://{host}:{port}/api")
    
    # 启动应用
    app.run(host=host, port=port, debug=debug)