#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API 路由模块
整合所有 API 路由
"""

from flask import Blueprint
from routes.user_api import user_api_bp
from routes.wechat import wechat_bp
from routes.file_api import file_api_bp, file_api_compat_bp
from routes.location_api import location_api_bp
from routes.food_api import food_api_bp
from routes.record_api import record_api_bp

# 创建主 API 蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 注册子蓝图
api_bp.register_blueprint(user_api_bp)
api_bp.register_blueprint(wechat_bp)
api_bp.register_blueprint(file_api_bp)
api_bp.register_blueprint(file_api_compat_bp)
api_bp.register_blueprint(location_api_bp)
api_bp.register_blueprint(food_api_bp)
api_bp.register_blueprint(record_api_bp)

# 可以在这里添加其他模块的路由
# from routes.product_routes import product_bp
# api_bp.register_blueprint(product_bp)
