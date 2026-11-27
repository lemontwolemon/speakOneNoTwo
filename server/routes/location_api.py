#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Location API 接口模块
实现以下接口：
1) 添加地点记录
2) 根据 id 查询地点详情
3) 查询当前 coupleId 的所有地点
"""

from flask import Blueprint, request, jsonify
from service import db_service
from utils.auth_decorator import require_openid
import logging
import uuid
from datetime import datetime

location_api_bp = Blueprint('location_api', __name__, url_prefix='/location')

logger = logging.getLogger(__name__)


def _get_couple_id_from_headers() -> str:
    """从请求头里读取 coupleId（大小写不敏感）。"""
    # Flask 的 headers 是不区分大小写的，这里兼容常见写法
    return request.headers.get('coupleId') or request.headers.get('coupleid') or request.headers.get('COUPLEID')


def _get_create_by_from_headers() -> str:
    """从请求头里读取 createBy（大小写不敏感）。"""
    return request.headers.get('openid') or request.headers.get('openId') or request.headers.get('OPENID')


@location_api_bp.route('/add', methods=['POST'])
@require_openid
def add_location():
    """
    添加地点记录。
    - id: 服务端生成（uuid）
    - coupleId: 从请求头读取
    - 其他字段从前端传入：longitude, latitude, title, content, files
    """
    try:
        couple_id = _get_couple_id_from_headers()
        if not couple_id:
            return jsonify({'success': False, 'message': '缺少请求头 coupleId'}), 400
        create_by = _get_create_by_from_headers()
        if not create_by:
            return jsonify({'success': False, 'message': '缺少请求头 createBy'}), 400

        data = request.get_json(silent=True) or {}

        longitude = data.get('longitude')
        latitude = data.get('latitude')
        title = data.get('title')
        content = data.get('content')
        files = data.get('files')

        # 基础校验（经纬度必传）
        if longitude is None or latitude is None:
            return jsonify({'success': False, 'message': '缺少经纬度参数'}), 400

        location_id = uuid.uuid4().hex
        create_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        sql = (
            "INSERT INTO location (id, longitude, latitude, title, content, files, coupleId, createBy, createTime) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
        )
        params = (
            location_id,
            longitude,
            latitude,
            title,
            content,
            files,
            couple_id,
            create_by,
            create_time,
        )

        db_service.execute_update(sql, params)
        # 同步写入 record 表（type=0，createBy=请求头 coupleId，file=files，userId=请求头 openid）
        try:
            record_sql = (
                "INSERT INTO `record` (`id`, `createBy`, `createTime`, `type`, `file`, `userId`) "
                "VALUES (%s, %s, %s, %s, %s, %s)"
            )
            record_params = (
                uuid.uuid4().hex,
                couple_id,
                create_time,
                0,
                files,
                create_by,
            )
            db_service.execute_update(record_sql, record_params)
        except Exception as e:
            logger.error(f"写入 record 失败（location/add 后置记录）：{e}")

        return jsonify({
            'success': True,
            'message': '地点创建成功',
            'data': {
                'id': location_id,
                'longitude': longitude,
                'latitude': latitude,
                'title': title,
                'content': content,
                'files': files,
                'coupleId': couple_id,
                'createBy': create_by,
                'createTime': create_time,
            }
        })
    except Exception as e:
        logger.error(f"创建地点失败: {e}")
        return jsonify({'success': False, 'message': f'创建地点失败: {str(e)}'}), 500


@location_api_bp.route('/getById', methods=['POST'])
@require_openid
def get_location_by_id():
    """根据 id 查询地点详情。"""
    try:
        data = request.get_json(silent=True) or {}
        location_id = data.get('id')
        if not location_id:
            return jsonify({'success': False, 'message': '缺少id参数'}), 400

        sql = (
            "SELECT id, longitude, latitude, title, content, files, coupleId, createBy, createTime "
            "FROM location WHERE id = %s"
        )
        row = db_service.execute_query_one(sql, (location_id,))

        if not row:
            return jsonify({'success': False, 'message': '记录不存在'}), 404

        record = {
            'id': row[0],
            'longitude': row[1],
            'latitude': row[2],
            'title': row[3],
            'content': row[4],
            'files': row[5],
            'coupleId': row[6],
            'createBy': row[7],
            'createTime': row[8],
        }

        return jsonify({'success': True, 'data': record, 'message': '获取成功'})
    except Exception as e:
        logger.error(f"查询地点失败: {e}")
        return jsonify({'success': False, 'message': f'查询地点失败: {str(e)}'}), 500


@location_api_bp.route('/list', methods=['POST'])
@require_openid
def list_locations():
    """
    查询当前请求头 coupleId 下的所有地点记录。
    为避免数据泄露，按 coupleId 过滤。
    """
    try:
        couple_id = _get_couple_id_from_headers()
        if not couple_id:
            return jsonify({'success': False, 'message': '缺少请求头 coupleId'}), 400

        sql = (
            "SELECT l.id, l.longitude, l.latitude, l.title, l.content, l.files, l.coupleId, l.createBy, l.createTime, u.nickname AS createByNickname "
            "FROM location l LEFT JOIN user u ON u.id = l.createBy "
            "WHERE l.coupleId = %s ORDER BY l.createTime DESC"
        )
        rows = db_service.base_dao.execute_query(sql, (couple_id,))

        data = [
            {
                'id': r[0],
                'longitude': r[1],
                'latitude': r[2],
                'title': r[3],
                'content': r[4],
                'files': r[5],
                'coupleId': r[6],
                'createBy': r[7],
                'createTime': (r[8].strftime('%Y-%m-%d %H:%M:%S') if hasattr(r[8], 'strftime') else (r[8] if isinstance(r[8], str) else str(r[8]))),
                'nickname': r[9],
            }
            for r in rows
        ]

        return jsonify({'success': True, 'data': data, 'message': '获取成功'})
    except Exception as e:
        logger.error(f"查询地点列表失败: {e}")
        return jsonify({'success': False, 'message': f'查询地点列表失败: {str(e)}'}), 500


