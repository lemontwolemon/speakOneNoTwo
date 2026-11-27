#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的微信小程序登录接口
只返回openid
"""

import requests
import os
from flask import Blueprint, request, jsonify
from service import db_service
from routes.user_api import get_user_by_id, add_user

# 创建蓝图
wechat_bp = Blueprint('wechat', __name__, url_prefix='/wechat')

# 微信小程序配置
WECHAT_APPID = os.getenv('WECHAT_APPID', 'wxb9daef04b99bb1ed')
WECHAT_SECRET = os.getenv('WECHAT_SECRET', '')
WECHAT_LOGIN_URL = 'https://api.weixin.qq.com/sns/jscode2session'

@wechat_bp.route('/login', methods=['POST'])
def wechat_login():
    """
    微信小程序登录 - 返回openid
    
    请求参数:
        code: 微信小程序登录凭证
        userInfo: 用户信息（可选）
            - nickName: 用户昵称
    """
    try:
        data = request.get_json()
        if not data or 'code' not in data:
            return jsonify({
                'success': False,
                'message': '缺少code参数'
            }), 400
        
        code = data['code']
        
        # 调用微信API获取openid
        params = {
            'appid': WECHAT_APPID,
            'secret': WECHAT_SECRET,
            'js_code': code,
            'grant_type': 'authorization_code'
        }
        
        response = requests.get(WECHAT_LOGIN_URL, params=params, timeout=10)
        result = response.json()
        
        if 'errcode' in result:
            return jsonify({
                'success': False,
                'message': result.get('errmsg', '微信登录失败'),
                'errcode': result.get('errcode')
            }), 400
        
        # 获取微信返回的数据
        openid = result.get('openid')
        
        # 检查用户是否已存在
        existing_user = None
        try:
            existing_user = db_service.execute_query_one(
                "SELECT id, nickname, avatar, spouseId, coupleId FROM user WHERE id = %s", 
                (openid,)
            )
        except Exception as e:
            print(f"查询用户失败: {e}")
        
        if existing_user:
            # 用户已存在，直接调用getUserById函数获取完整用户信息
            try:
                # 临时修改request.get_json()来模拟请求数据
                original_get_json = request.get_json
                request.get_json = lambda: {"id": openid}
                
                # 临时设置请求头中的openid
                original_headers = request.headers
                # 创建一个新的字典来存储请求头
                new_headers = dict(request.headers)
                new_headers['openid'] = openid
                request.headers = new_headers
                
                # 调用getUserById函数
                response = get_user_by_id()
                # get_user_by_id返回的是tuple，需要解包
                if isinstance(response, tuple):
                    response_obj, status_code = response
                    response_data = response_obj.get_json()
                else:
                    response_data = response.get_json()
                
                # 恢复原始函数和请求头
                request.get_json = original_get_json
                request.headers = original_headers
                
                if response_data.get('success'):
                    userInfo = response_data['data']
                    print(userInfo)
                else:
                    # 如果获取失败，使用基本信息并查询loveDate
                    userInfo = {
                        'id': existing_user[0],
                        'nickname': existing_user[1],
                        'avatar': existing_user[2],
                        'spouseId': existing_user[3],
                        'coupleId': existing_user[4],
                    }
                    
                    # 查询loveDate
                    if existing_user[4]:  # coupleId存在
                        try:
                            couple_info = db_service.execute_query_one(
                                "SELECT loveDate FROM couple WHERE coupleId = %s",
                                (existing_user[4],)
                            )
                            if couple_info:
                                userInfo['loveDate'] = couple_info[0].strftime('%Y-%m-%d') if couple_info[0] else None
                            else:
                                userInfo['loveDate'] = None
                        except Exception as e:
                            print(f"查询loveDate失败: {e}")
                            userInfo['loveDate'] = None
                    else:
                        userInfo['loveDate'] = None
            except Exception as e:
                print(f"调用getUserById失败: {e}")
                # 恢复原始函数和请求头
                request.get_json = original_get_json
                request.headers = original_headers
                # 如果获取失败，使用基本信息并查询loveDate
                userInfo = {
                    'id': existing_user[0],
                    'nickname': existing_user[1],
                    'avatar': existing_user[2],
                    'spouseId': existing_user[3],
                    'coupleId': existing_user[4],
                }
                
                # 查询loveDate
                if existing_user[4]:  # coupleId存在
                    try:
                        couple_info = db_service.execute_query_one(
                            "SELECT loveDate FROM couple WHERE coupleId = %s",
                            (existing_user[4],)
                        )
                        if couple_info:
                            userInfo['loveDate'] = couple_info[0].strftime('%Y-%m-%d') if couple_info[0] else None
                        else:
                            userInfo['loveDate'] = None
                    except Exception as e:
                        print(f"查询loveDate失败: {e}")
                        userInfo['loveDate'] = None
                else:
                    userInfo['loveDate'] = None
        else:
            # 用户不存在，使用add_user接口创建新用户
            try:
                # 临时修改request.get_json()来模拟请求数据
                original_get_json = request.get_json
                request.get_json = lambda: {"id": openid, "nickname": "熊熊村居民"}
                
                # 临时设置请求头中的openid
                original_headers = request.headers
                # 创建一个新的字典来存储请求头
                new_headers = dict(request.headers)
                new_headers['openid'] = openid
                request.headers = new_headers
                
                # 调用add_user函数
                response = add_user()
                # add_user返回的是tuple，需要解包
                if isinstance(response, tuple):
                    response_obj, status_code = response
                    response_data = response_obj.get_json()
                else:
                    response_data = response.get_json()
                
                # 恢复原始函数和请求头
                request.get_json = original_get_json
                request.headers = original_headers
                
                if response_data.get('success'):
                    userInfo = response_data['data']
                    # 新用户没有coupleId，所以loveDate为null
                    userInfo['loveDate'] = None
                else:
                    # 如果创建失败，返回错误
                    return jsonify({
                        'success': False,
                        'message': f'创建用户失败: {response_data.get("message")}'
                    }), 500
                    
            except Exception as e:
                print(f"调用add_user失败: {e}")
                # 恢复原始函数和请求头
                request.get_json = original_get_json
                request.headers = original_headers
                return jsonify({
                    'success': False,
                    'message': f'创建用户失败: {str(e)}'
                }), 500
        
        return jsonify({
            'success': True,
            'openid': openid,
            'userInfo': userInfo
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'服务器错误: {str(e)}'
        }), 500
