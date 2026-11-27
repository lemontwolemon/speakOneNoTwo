#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
响应工具模块
提供统一的 API 响应格式
"""

from flask import jsonify
from typing import Any, Dict, Optional, Union

class ResponseUtils:
    """响应工具类"""
    
    @staticmethod
    def success(data: Any = None, message: str = "操作成功", status_code: int = 200) -> tuple:
        """
        成功响应
        
        Args:
            data: 响应数据
            message: 响应消息
            status_code: HTTP状态码
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': True,
            'message': message,
            'data': data
        }
        return jsonify(response), status_code
    
    @staticmethod
    def error(message: str = "操作失败", error_code: str = None, 
              status_code: int = 400, data: Any = None) -> tuple:
        """
        错误响应
        
        Args:
            message: 错误消息
            error_code: 错误代码
            status_code: HTTP状态码
            data: 额外数据
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': error_code,
            'data': data
        }
        return jsonify(response), status_code
    
    @staticmethod
    def validation_error(errors: Dict[str, str], message: str = "参数验证失败") -> tuple:
        """
        参数验证错误响应
        
        Args:
            errors: 验证错误详情
            message: 错误消息
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': 'VALIDATION_ERROR',
            'data': {
                'errors': errors
            }
        }
        return jsonify(response), 400
    
    @staticmethod
    def not_found(message: str = "资源不存在", resource: str = None) -> tuple:
        """
        资源不存在响应
        
        Args:
            message: 错误消息
            resource: 资源类型
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': 'NOT_FOUND',
            'data': {
                'resource': resource
            }
        }
        return jsonify(response), 404
    
    @staticmethod
    def unauthorized(message: str = "未授权访问") -> tuple:
        """
        未授权响应
        
        Args:
            message: 错误消息
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': 'UNAUTHORIZED'
        }
        return jsonify(response), 401
    
    @staticmethod
    def forbidden(message: str = "禁止访问") -> tuple:
        """
        禁止访问响应
        
        Args:
            message: 错误消息
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': 'FORBIDDEN'
        }
        return jsonify(response), 403
    
    @staticmethod
    def server_error(message: str = "服务器内部错误", error_code: str = None) -> tuple:
        """
        服务器错误响应
        
        Args:
            message: 错误消息
            error_code: 错误代码
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': False,
            'message': message,
            'error_code': error_code or 'INTERNAL_SERVER_ERROR'
        }
        return jsonify(response), 500
    
    @staticmethod
    def paginated_response(data: list, pagination: Dict[str, Any], 
                          message: str = "查询成功") -> tuple:
        """
        分页响应
        
        Args:
            data: 数据列表
            pagination: 分页信息
            message: 响应消息
            
        Returns:
            (jsonify对象, 状态码)
        """
        response = {
            'success': True,
            'message': message,
            'data': data,
            'pagination': pagination
        }
        return jsonify(response), 200

# 创建全局实例
response_utils = ResponseUtils()
