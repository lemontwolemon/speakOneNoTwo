#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Record API 接口模块
提供获取 record 表所有数据的接口。

表结构字段（假设）：id, createBy, createTime, type, file
"""

from flask import Blueprint, jsonify, request
from service import db_service
from utils.pagination import paginate
from utils.auth_decorator import require_openid
import logging


record_api_bp = Blueprint('record_api', __name__, url_prefix='/record')

logger = logging.getLogger(__name__)


@record_api_bp.route('/list', methods=['POST'])
@require_openid
@paginate(default_page_size=10, max_page_size=100)
def list_records():
    """
    获取 record 表所有数据。
    """
    try:
        # 从请求头里读取 coupleId（大小写不敏感）并按 createBy 过滤
        couple_id = request.headers.get('coupleId') or request.headers.get('coupleid') or request.headers.get('COUPLEID')
        if not couple_id:
            return jsonify({'success': False, 'message': '缺少请求头 coupleId'}), 400

        sql = (
            "SELECT r.`id`, r.`createBy`, r.`createTime`, r.`type`, r.`file`, r.`userId`, u.`nickname`, u.`avatar` "
            "FROM `record` r LEFT JOIN `user` u ON u.`id` = r.`userId` "
            "WHERE r.`createBy` = %s ORDER BY r.`createTime` DESC"
        )
        rows = db_service.base_dao.execute_query(sql, (couple_id,))

        data_list = [
            {
                'id': r[0],
                'createBy': r[1],
                'createTime': (r[2].strftime('%Y-%m-%d %H:%M') if hasattr(r[2], 'strftime') else (r[2] if isinstance(r[2], str) else str(r[2]))),
                'type': r[3],
                'file': r[4],
                'user': {
                    'id': r[5],
                    'nickname': r[6],
                    'avatar': r[7],
                }
            }
            for r in rows
        ]
        # 交由分页装饰器统一切片与响应包装
        return data_list
    except Exception as e:
        logger.error(f"查询 record 列表失败: {e}")
        return jsonify({'success': False, 'message': f'查询失败: {str(e)}'}), 500


