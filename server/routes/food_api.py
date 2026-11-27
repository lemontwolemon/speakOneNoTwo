#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Food API 接口模块
实现：
1) 新增 food 记录
2) 查询当前用户（按其 coupleId）下的 food 列表，支持可选 status 过滤
表结构字段：id, name, desc, status, file, createTime, createBy
注意：`desc` 为 SQL 关键字，SQL 中需使用反引号包裹。
"""

from flask import Blueprint, request, jsonify
from service import db_service
from utils.auth_decorator import require_openid
from utils.pagination import paginate
import logging
import uuid
from datetime import datetime


food_api_bp = Blueprint('food_api', __name__, url_prefix='/food')

logger = logging.getLogger(__name__)


def _get_couple_id_by_openid() -> str:
    """根据请求头 openid 查询 user 表中的 coupleId。"""
    openid = request.headers.get('openid') or request.headers.get('openId') or request.headers.get('OPENID')
    if not openid:
        return None
    row = db_service.execute_query_one("SELECT coupleId FROM user WHERE id = %s", (openid,))
    return row[0] if row else None


@food_api_bp.route('/getById', methods=['POST'])
@require_openid
def get_food_by_id():
    """根据 id 获取 food 详情（仅允许获取当前用户 coupleId 下的数据）。"""
    try:
        couple_id = _get_couple_id_by_openid()
        if not couple_id:
            return jsonify({'success': False, 'message': '用户未绑定 coupleId 或不存在'}), 400

        data = request.get_json(silent=True) or {}
        food_id = data.get('id')
        if not food_id:
            return jsonify({'success': False, 'message': '缺少id参数'}), 400

        sql = (
            "SELECT `id`, `name`, `desc`, `status`, `file`, `createTime`, `createBy` "
            "FROM food WHERE `id` = %s AND `createBy` = %s"
        )
        row = db_service.execute_query_one(sql, (food_id, couple_id))

        if not row:
            return jsonify({'success': False, 'message': '记录不存在'}), 404

        record = {
            'id': row[0],
            'name': row[1],
            'desc': row[2],
            'status': row[3],
            'file': row[4],
            'createTime': row[5],
            'createBy': row[6],
        }

        return jsonify({'success': True, 'data': record, 'message': '获取成功'})
    except Exception as e:
        logger.error(f"查询 food 详情失败: {e}")
        return jsonify({'success': False, 'message': f'查询失败: {str(e)}'}), 500


@food_api_bp.route('/add', methods=['POST'])
@require_openid
def add_food():
    try:
        couple_id = _get_couple_id_by_openid()
        if not couple_id:
            return jsonify({'success': False, 'message': '用户未绑定 coupleId 或不存在'}), 400

        data = request.get_json(silent=True) or {}

        name = data.get('name')
        desc = data.get('desc')
        status = data.get('status', 0)
        file_val = data.get('file')

        if not name:
            return jsonify({'success': False, 'message': '缺少必填参数 name'}), 400

        food_id = uuid.uuid4().hex
        create_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        sql = (
            "INSERT INTO food (`id`, `name`, `desc`, `status`, `file`, `createTime`, `createBy`) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)"
        )
        params = (
            food_id,
            name,
            desc,
            status,
            file_val,
            create_time,
            couple_id,
        )

        db_service.execute_update(sql, params)
        # 同步写入 record 表（type=1，createBy=当前用户 coupleId，file=file_val，userId=请求头 openid）
        try:
            record_sql = (
                "INSERT INTO `record` (`id`, `createBy`, `createTime`, `type`, `file`, `userId`) "
                "VALUES (%s, %s, %s, %s, %s, %s)"
            )
            record_params = (
                uuid.uuid4().hex,
                couple_id,
                create_time,
                1,
                file_val,
                request.headers.get('openid') or request.headers.get('openId') or request.headers.get('OPENID'),
            )
            db_service.execute_update(record_sql, record_params)
        except Exception as e:
            logger.error(f"写入 record 失败（food/add 后置记录）：{e}")

        return jsonify({
            'success': True,
            'message': '创建成功',
            'data': {
                'id': food_id,
                'name': name,
                'desc': desc,
                'status': status,
                'file': file_val,
                'createTime': create_time,
                'createBy': couple_id,
            }
        }), 200
    except Exception as e:
        logger.error(f"创建 food 失败: {e}")
        return jsonify({'success': False, 'message': f'创建失败: {str(e)}'}), 500


@food_api_bp.route('/list', methods=['POST'])
@require_openid
@paginate(default_page_size=10, max_page_size=100)
def list_food():
    """
    查询 food 列表：
    - 仅返回 createBy 等于当前用户 coupleId 的记录
    - body 可选传参 status；不传则返回所有
    """
    try:
        couple_id = _get_couple_id_by_openid()
        if not couple_id:
            return jsonify({'success': False, 'message': '用户未绑定 coupleId 或不存在'}), 400

        data = request.get_json(silent=True) or {}
        status = data.get('status', None)

        base_sql = (
            "SELECT `id`, `name`, `desc`, `status`, `file`, `createTime`, `createBy` "
            "FROM food WHERE `createBy` = %s"
        )
        params = [couple_id]
        if status is not None:
            base_sql += " AND `status` = %s"
            params.append(status)
        base_sql += " ORDER BY `createTime` DESC"

        rows = db_service.base_dao.execute_query(base_sql, tuple(params))

        data_list = [
            {
                'id': r[0],
                'name': r[1],
                'desc': r[2],
                'status': r[3],
                'file': r[4],
                'createTime': r[5],
                'createBy': r[6],
            }
            for r in rows
        ]

        # 装饰器接管分页与响应
        return data_list
    except Exception as e:
        logger.error(f"查询 food 列表失败: {e}")
        return jsonify({'success': False, 'message': f'查询失败: {str(e)}'}), 500


