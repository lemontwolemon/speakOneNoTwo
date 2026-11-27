#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户API接口模块
提供完整的用户相关API接口
"""

from flask import Blueprint, request, jsonify
from service import db_service
import logging
from datetime import datetime
from utils.auth_decorator import require_openid
import uuid

# 创建蓝图
user_api_bp = Blueprint('user_api', __name__, url_prefix='/user')

# 配置日志
logger = logging.getLogger(__name__)

@user_api_bp.route('/getUserById', methods=['POST'])
@require_openid
def get_user_by_id():
    """
    根据用户ID获取用户信息
    """
    try:
        data = request.get_json()
        if not data or 'id' not in data:
            return jsonify({
                'success': False,
                'message': '缺少id参数'
            }), 400
        
        id = data['id']
        
        # 查询用户信息
        user = db_service.execute_query_one(
            "SELECT id, nickname, avatar, spouseId, coupleId FROM user WHERE id = %s",
            (id,)
        )
        
        if not user:
            return jsonify({
                'success': False,
                'message': '用户不存在'
            }), 404
        
        # 构建返回数据
        user_info = {
            'id': user[0],
            'nickname': user[1],
            'avatar': user[2],
            'spouseId': user[3],
            'coupleId': user[4]
        }
        
        # 如果用户有coupleId，查询couple表中的loveDate
        if user[4]:  # coupleId存在
            couple_info = db_service.execute_query_one(
                "SELECT loveDate FROM couple WHERE coupleId = %s",
                (user[4],)
            )
            
            if couple_info:
                user_info['loveDate'] = couple_info[0].strftime('%Y-%m-%d') if couple_info[0] else None
            else:
                user_info['loveDate'] = None
        else:
            user_info['loveDate'] = None
        
        return jsonify({
            'success': True,
            'data': user_info,
            'message': '获取用户信息成功'
        })
        
    except Exception as e:
        logger.error(f"获取用户信息失败: {e}")
        return jsonify({
            'success': False,
            'message': f'获取用户信息失败: {str(e)}'
        }), 500

@user_api_bp.route('/add', methods=['POST'])
def add_user():
    """
    创建新用户
    """
    try:
        data = request.get_json()
        if not data or 'id' not in data:
            return jsonify({
                'success': False,
                'message': '缺少id参数'
            }), 400
        
        user_id = data['id']
        nickname = data.get('nickname', '熊熊村居民')
        avatar = data.get('avatar', 'default')
        
        # 检查用户是否已存在
        existing_user = db_service.execute_query_one(
            "SELECT id FROM user WHERE id = %s",
            (user_id,)
        )
        
        if existing_user:
            return jsonify({
                'success': False,
                'message': '用户已存在'
            }), 409
        
        # 创建新用户
        try:
            current_time = datetime.now().strftime('%Y-%m-%d')
            
            db_service.create_user(
                nickname=nickname,
                id=user_id,
                createTime=current_time,
                avatar=avatar
            )
            
            # 获取新创建的用户信息
            user = db_service.execute_query_one(
                "SELECT id, nickname, createTime, avatar FROM user WHERE id = %s",
                (user_id,)
            )
            
            if user:
                user_info = {
                    'id': user[0],
                    'nickname': user[1],
                    'createTime': user[2].strftime('%Y-%m-%d %H:%M:%S') if user[2] else None,
                    'avatar': user[3]
                }
                
                return jsonify({
                    'success': True,
                    'data': user_info,
                    'message': '用户创建成功'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': '用户创建失败'
                }), 500
                
        except Exception as e:
            logger.error(f"创建用户失败: {e}")
            return jsonify({
                'success': False,
                'message': f'创建用户失败: {str(e)}'
            }), 500
            
    except Exception as e:
        logger.error(f"添加用户失败: {e}")
        return jsonify({
            'success': False,
            'message': f'添加用户失败: {str(e)}'
        }), 500

@user_api_bp.route('/update', methods=['POST'])
@require_openid
def update_user():
    """
    更新用户信息
    接收id、nickname、avatar、loveDate四个字段
    更新user表中的nickname和avatar字段
    更新couple表中对应coupleId的loveDate字段
    """
    try:
        data = request.get_json()
        if not data or 'id' not in data:
            return jsonify({
                'success': False,
                'message': '缺少id参数'
            }), 400
        
        id = data['id']
        nickname = data.get('nickname')
        avatar = data.get('avatar')
        love_date = data.get('loveDate')
        
        # 检查用户是否存在
        existing_user = db_service.execute_query_one(
            "SELECT id, coupleId FROM user WHERE id = %s",
            (id,)
        )
                
        if not existing_user:
            return jsonify({
                'success': False,
                'message': '用户不存在'
            }), 404
        
        user_couple_id = existing_user[1]
        
        # 构建user表更新字段
        user_update_fields = []
        user_params = []
        
        if nickname is not None:
            user_update_fields.append('nickname = %s')
            user_params.append(nickname)
        
        if avatar is not None:
            user_update_fields.append('avatar = %s')
            user_params.append(avatar)
        
        if not user_update_fields and love_date is None:
            return jsonify({
                'success': False,
                'message': '没有需要更新的字段'
            }), 400
        
        # 执行user表更新
        if user_update_fields:
            user_update_fields.append('updateTime = NOW()')
            user_params.append(id)
            
            user_sql = f"UPDATE user SET {', '.join(user_update_fields)} WHERE id = %s"
            
            # 先检查用户是否真的存在
            check_user = db_service.execute_query_one(
                "SELECT id, nickname, avatar FROM user WHERE id = %s",
                (id,)
            )
            
            user_result = db_service.execute_update(user_sql, tuple(user_params))
            
            # 更新后再次检查
            check_user_after = db_service.execute_query_one(
                "SELECT id, nickname, avatar FROM user WHERE id = %s",
                (id,)
            )
            
            if user_result == 0:
                # 检查是否是因为数据没有变化导致的
                if check_user == check_user_after:
                    logger.info("数据没有变化，跳过user表更新")
                else:
                    return jsonify({
                        'success': False,
                        'message': f'用户信息更新失败，SQL: {user_sql}, 参数: {user_params}'
                    }), 400
        
        # 执行couple表更新
        couple_result = 0
        if love_date is not None and user_couple_id:
            # 先检查couple记录是否存在并获取当前loveDate
            couple_exists = db_service.execute_query_one(
                "SELECT coupleId, loveDate FROM couple WHERE coupleId = %s",
                (user_couple_id,)
            )
            
            if not couple_exists:
                return jsonify({
                    'success': False,
                    'message': f'couple记录不存在，coupleId: {user_couple_id}'
                }), 400
            
            current_love_date = couple_exists[1]
            
            # 如果loveDate相同，跳过更新
            if current_love_date and str(current_love_date) == str(love_date):
                couple_result = 1  
            else:
                couple_sql = "UPDATE couple SET loveDate = %s WHERE coupleId = %s"
                couple_result = db_service.execute_update(couple_sql, (love_date, user_couple_id))
            
            if couple_result == 0:
                return jsonify({
                    'success': False,
                    'message': f'couple信息更新失败，coupleId: {user_couple_id}'
                }), 400
        elif love_date is not None and not user_couple_id:
            return jsonify({
                'success': False,
                'message': '用户没有绑定配偶关系，无法更新loveDate'
            }), 400
        
        # 获取更新后的用户信息
        updated_user = db_service.execute_query_one(
            "SELECT id, nickname, avatar, spouseId, createTime, updateTime FROM user WHERE id = %s",
            (id,)
        )
        
        # 获取更新后的couple信息
        updated_couple = None
        if user_couple_id:
            updated_couple = db_service.execute_query_one(
                "SELECT coupleId, loveDate FROM couple WHERE coupleId = %s",
                (user_couple_id,)
            )
        
        user_info = {
            'id': updated_user[0],
            'nickname': updated_user[1],
            'avatar': updated_user[2],
            'spouseId': updated_user[3],
            'createTime': updated_user[4].strftime('%Y-%m-%d %H:%M:%S') if updated_user[4] else None,
            'updateTime': updated_user[5].strftime('%Y-%m-%d %H:%M:%S') if updated_user[5] else None
        }
        
        # 如果更新了couple信息，添加到返回数据中
        if updated_couple:
            user_info['coupleId'] = updated_couple[0]
            user_info['loveDate'] = updated_couple[1].strftime('%Y-%m-%d') if updated_couple[1] else None
        
        return jsonify({
            'success': True,
            'data': user_info,
            'message': '用户信息更新成功'
        })
            
    except Exception as e:
        logger.error(f"更新用户信息失败: {e}")
        return jsonify({
            'success': False,
            'message': f'更新用户信息失败: {str(e)}'
        }), 500

@user_api_bp.route('/bindSpouse', methods=['POST'])
@require_openid
def bind_spouse():
    """
    绑定配偶关系
    """
    try:
        data = request.get_json()
        if not data or 'spouseId' not in data:
            return jsonify({
                'success': False,
                'message': '缺少spouseId参数'
            }), 400
        
        # 从请求头获取当前用户的openid
        current_user_id = request.openid
        spouse_id = data['spouseId']
        
        # 检查配偶用户是否存在
        existing_spouse = db_service.execute_query_one(
            "SELECT id FROM user WHERE id = %s", 
            (spouse_id,)
        )
        
        if not existing_spouse:
            return jsonify({
                'success': False,
                'message': '配偶用户不存在'
            }), 404
        
        # 生成随机的coupleId
        couple_id = str(uuid.uuid4())
        
        # 获取当前日期
        current_date = datetime.now().strftime('%Y-%m-%d')
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 执行双向绑定
        db_service.bind_spouse(current_user_id, spouse_id, couple_id)
        
        # 创建couple记录
        # inviterId为传入的spouseId，inviteeId为当前用户id
        db_service.create_couple_record(
            coupleId=couple_id,
            inviterId=spouse_id,
            inviteeId=current_user_id,
            loveDate=current_date,
            createTime=current_time
        )
        
        # 获取绑定后的完整用户信息
        updated_user = db_service.execute_query_one(
            "SELECT id, nickname, avatar, spouseId, coupleId, createTime, updateTime FROM user WHERE id = %s",
            (current_user_id,)
        )
        
        # 获取couple信息
        couple_info = db_service.execute_query_one(
            "SELECT coupleId, loveDate FROM couple WHERE coupleId = %s",
            (couple_id,)
        )
        
        # 构建完整的用户信息
        user_info = {
            'id': updated_user[0],
            'nickname': updated_user[1],
            'avatar': updated_user[2],
            'spouseId': updated_user[3],
            'coupleId': updated_user[4],
            'createTime': updated_user[5].strftime('%Y-%m-%d %H:%M:%S') if updated_user[5] else None,
            'updateTime': updated_user[6].strftime('%Y-%m-%d %H:%M:%S') if updated_user[6] else None
        }
        
        # 添加couple信息
        if couple_info:
            user_info['loveDate'] = couple_info[1].strftime('%Y-%m-%d') if couple_info[1] else None
        
        return jsonify({
            'success': True,
            'message': '配偶绑定成功',
            'data': user_info
        })
        
    except Exception as e:
        logger.error(f"绑定配偶失败: {e}")
        return jsonify({
            'success': False,
            'message': f'绑定配偶失败: {str(e)}'
        }), 500
