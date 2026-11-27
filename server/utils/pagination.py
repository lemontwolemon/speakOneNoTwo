#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分页装饰器
用法：

@paginate()  # 可传默认页大小等参数
def list_xxx():
    # 成功时返回列表（未分页的原始 list），装饰器会统一分页并返回标准响应
    return data_list

兼容：当被装饰函数已经返回 Flask Response 时，装饰器将原样返回不做处理。
"""

from functools import wraps
from typing import Any, Dict, Tuple
from flask import request, Response
from utils.response_utils import response_utils


def _parse_pagination_from_request(default_page: int, default_page_size: int, max_page_size: int) -> Tuple[int, int]:
    """从请求(query/body)解析分页参数。"""
    # query 优先于 body
    args = request.args or {}
    json_body = request.get_json(silent=True) or {}

    def _get_int(key: str, alt_key: str = None, default: int = 0) -> int:
        value = args.get(key)
        if value is None and alt_key:
            value = args.get(alt_key)
        if value is None:
            value = json_body.get(key)
        if value is None and alt_key:
            value = json_body.get(alt_key)
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    page = _get_int('page', default=default_page)
    page_size = _get_int('pageSize', 'page_size', default=default_page_size)

    if page <= 0:
        page = default_page
    if page_size <= 0:
        page_size = default_page_size
    if page_size > max_page_size:
        page_size = max_page_size

    return page, page_size


def paginate(default_page: int = 1, default_page_size: int = 10, max_page_size: int = 100):
    """
    通用分页装饰器：
    - 被装饰函数在成功时应返回「未分页的 list」或 (list, total)。
    - 本装饰器会读取 page/pageSize，切片并返回统一分页响应。
    - 若被装饰函数返回的是 Flask Response，则原样透传（常用于异常场景）。
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            page, page_size = _parse_pagination_from_request(default_page, default_page_size, max_page_size)

            result = func(*args, **kwargs)

            # 透传已构造的 Flask Response（包括 (Response, status) 形式）
            if isinstance(result, Response):
                return result
            if isinstance(result, tuple) and result and isinstance(result[0], Response):
                return result

            # 允许 (data_list, total) 的返回
            total = None
            data_list = result
            if isinstance(result, tuple) and len(result) >= 1:
                data_list = result[0]
                if len(result) >= 2 and isinstance(result[1], int):
                    total = result[1]

            if data_list is None:
                data_list = []

            if total is None:
                try:
                    total = len(data_list)
                except Exception:
                    total = 0

            # 计算切片
            start = (page - 1) * page_size
            end = start + page_size
            try:
                paged = data_list[start:end]
            except Exception:
                # 如果 data_list 不是可切片对象，直接当成单元素列表处理
                paged = [data_list] if data_list is not None else []

            # 分页信息
            total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
            pagination: Dict[str, Any] = {
                'page': page,
                'pageSize': page_size,
                'total': total,
                'totalPages': total_pages,
                'hasNext': page < total_pages,
                'hasPrev': page > 1 and total_pages > 0,
            }

            return response_utils.paginated_response(paged, pagination)

        return wrapper

    return decorator


