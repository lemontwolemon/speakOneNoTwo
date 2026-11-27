#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证装饰器模块
提供openid验证装饰器
"""

from functools import wraps
from flask import request, jsonify


def require_openid(f):
    """
    装饰器：检查请求头中是否包含openid
    如果没有openid则返回401错误
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 检查请求头中是否有openid
        openid = request.headers.get('openid')
        
        if not openid:
            return jsonify({
                'success': False,
                'message': '缺少openid，请先登录',
                'code': 401
            }), 401
        
        # 将openid添加到request中，方便后续使用
        request.openid = openid
        
        return f(*args, **kwargs)
    
    return decorated_function
