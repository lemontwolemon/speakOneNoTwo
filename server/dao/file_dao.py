#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件数据访问对象 (FileDAO)
负责对 `file` 表的增删改查。
"""

from typing import Optional
from dao.base_dao import BaseDAO
from config import config


class FileDAO(BaseDAO):
    """文件数据访问对象"""

    def __init__(self, env: str = 'default'):
        cfg = config[env]()
        super().__init__(
            host=cfg.DB_HOST,
            user=cfg.DB_USER,
            password=cfg.DB_PASSWORD,
            database=cfg.DB_NAME,
            charset=cfg.DB_CHARSET
        )

    def create_file(self, fileId: str, filename: str, extension: Optional[str], size: int,
                     path: str, createBy: Optional[str], createTime: str) -> int:
        """
        插入一条文件记录到 `file` 表。

        Args:
            fileId: 业务文件ID（UUID.hex）
            filename: 原始文件名
            extension: 扩展名（不含点）
            size: 文件大小（字节）
            path: 存储相对路径或绝对路径
            createBy: 创建人（用户ID）
            createTime: 创建时间字符串（例如 '2025-09-16 12:00:00'）

        Returns:
            受影响行数
        """
        sql = (
            "INSERT INTO file (fileId, filename, extension, size, path, createBy, createTime) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)"
        )
        params = (fileId, filename, extension, size, path, createBy, createTime)
        return self.execute_update(sql, params)


