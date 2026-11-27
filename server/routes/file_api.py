#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件服务 API
提供文件上传与按ID获取文件的接口。
保存位置：项目根目录下 `uploads/` 目录。
"""

import os
import uuid
from datetime import datetime
from flask import Blueprint, request, send_from_directory
from werkzeug.utils import secure_filename
from utils.response_utils import response_utils
from dao.file_dao import FileDAO
from utils.auth_decorator import require_openid


file_api_bp = Blueprint('file_api', __name__, url_prefix='/files')
# 兼容蓝图：实现 /api/file 与 /api/file/<file_id>
file_api_compat_bp = Blueprint('file_api_compat', __name__, url_prefix='/file')


def _get_upload_root_dir() -> str:
    # 项目根目录（包含 app.py 的目录）
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # uploads 目录位于项目根目录
    uploads_dir = os.path.join(project_root, 'uploads')
    return uploads_dir


def _ensure_upload_dir_exists(directory: str) -> None:
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)


@file_api_bp.route('/upload', methods=['POST'])
@require_openid
def upload_file():
    # 表单字段名约定为 'file'
    if 'file' not in request.files:
        return response_utils.validation_error({'file': '未找到文件字段'} , message='参数验证失败')

    file = request.files['file']
    if file.filename == '':
        return response_utils.validation_error({'file': '文件名为空'})

    # 安全处理原始文件名
    original_filename = secure_filename(file.filename)
    if not original_filename:
        return response_utils.validation_error({'file': '非法文件名'})

    # 生成文件ID，并保持原扩展名
    _, ext = os.path.splitext(original_filename)
    file_id = uuid.uuid4().hex
    stored_filename = f"{file_id}{ext}"

    uploads_dir = _get_upload_root_dir()
    _ensure_upload_dir_exists(uploads_dir)

    save_path = os.path.join(uploads_dir, stored_filename)
    try:
        file.save(save_path)
    except Exception as e:
        return response_utils.server_error(f"文件保存失败: {str(e)}")

    # 计算持久化信息
    size_bytes = os.path.getsize(save_path)
    extension = ext[1:] if ext.startswith('.') else ext
    relative_path = os.path.join('uploads', stored_filename)

    # 写入数据库（从请求中可选获取 createBy，无则为 None）
    create_by = request.headers.get('openid') or request.form.get('createBy') or None
    create_time = datetime.now().strftime('%Y-%m-%d')

    dao = FileDAO()
    try:
        dao.create_file(
            fileId=file_id,
            filename=original_filename,
            extension=extension or None,
            size=size_bytes,
            path=relative_path,
            createBy=create_by,
            createTime=create_time
        )
    except Exception as e:
        # 写库失败则删除物理文件，保持一致性
        try:
            os.remove(save_path)
        except Exception:
            pass
        return response_utils.server_error(f"写入数据库失败: {str(e)}")

    # 返回文件元信息与可访问URL
    data = {
        'file_id': file_id,
        'original_filename': original_filename,
        'stored_filename': stored_filename,
        'extension': extension,
        'size': size_bytes,
        'path': relative_path,
        'url': f"/api/files/{file_id}"
    }
    return response_utils.success(data=data, message='上传成功', status_code=200)


@file_api_bp.route('/<file_id>', methods=['GET'])
def get_file(file_id: str):
    if not file_id:
        return response_utils.validation_error({'file_id': 'file_id 必填'})

    uploads_dir = _get_upload_root_dir()
    if not os.path.exists(uploads_dir):
        return response_utils.not_found('文件不存在', resource='file')

    # 在目录中查找以 file_id 开头的文件（保留当初的扩展名）
    try:
        for name in os.listdir(uploads_dir):
            if name.startswith(file_id):
                # 发送文件内容
                return send_from_directory(directory=uploads_dir, path=name, as_attachment=True)
    except Exception as e:
        return response_utils.server_error(f"文件读取失败: {str(e)}")

    return response_utils.not_found('文件不存在', resource='file')

# 兼容路由：POST /api/file 指向相同上传逻辑
@file_api_compat_bp.route('', methods=['POST'])
@file_api_compat_bp.route('/', methods=['POST'])
@file_api_compat_bp.route('/upload', methods=['POST'])
def upload_file_compat():
    return upload_file()

@file_api_compat_bp.route('/<file_id>', methods=['GET'])
@file_api_compat_bp.route('/<file_id>/', methods=['GET'])
def get_file_compat(file_id: str):
    return get_file(file_id)


