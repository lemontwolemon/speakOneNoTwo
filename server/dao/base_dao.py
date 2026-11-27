#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础数据访问对象 (BaseDAO)
提供通用的数据库操作方法
"""

import pymysql
from contextlib import contextmanager
import logging
from typing import List, Tuple, Any, Optional, Dict

# 配置日志
logger = logging.getLogger(__name__)

class BaseDAO:
    """基础数据访问对象，提供通用的数据库操作方法"""
    
    def __init__(self, host='localhost', user='sanqiu', password='', 
                 database='', charset='utf8'):
        """
        初始化数据库连接参数
        
        Args:
            host: 数据库主机地址
            user: 数据库用户名
            password: 数据库密码
            database: 数据库名称
            charset: 字符集
        """
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.charset = charset
    
    def get_connection(self):
        """获取数据库连接"""
        try:
            conn = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                charset=self.charset,
                autocommit=True
            )
            logger.info("数据库连接成功")
            return conn
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            raise
    
    @contextmanager
    def get_cursor(self):
        """获取数据库游标的上下文管理器"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            yield cursor
        except Exception as e:
            logger.error(f"数据库操作失败: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def execute_query(self, sql: str, params: Optional[Tuple] = None) -> List[Tuple]:
        """
        执行查询语句
        
        Args:
            sql: SQL查询语句
            params: 查询参数
            
        Returns:
            查询结果列表
        """
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    
    def execute_query_one(self, sql: str, params: Optional[Tuple] = None) -> Optional[Tuple]:
        """
        执行查询语句，返回单条记录
        
        Args:
            sql: SQL查询语句
            params: 查询参数
            
        Returns:
            单条查询结果或None
        """
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()
    
    def execute_update(self, sql: str, params: Optional[Tuple] = None) -> int:
        """
        执行更新语句（INSERT, UPDATE, DELETE）
        
        Args:
            sql: SQL更新语句
            params: 更新参数
            
        Returns:
            受影响的行数
        """
        with self.get_cursor() as cursor:
            result = cursor.execute(sql, params)
            return result
    
    def execute_many(self, sql: str, params_list: List[Tuple]) -> int:
        """
        批量执行SQL语句
        
        Args:
            sql: SQL语句
            params_list: 参数列表
            
        Returns:
            受影响的总行数
        """
        with self.get_cursor() as cursor:
            result = cursor.executemany(sql, params_list)
            return result
    
    def execute_transaction(self, operations: List[Dict[str, Any]]) -> bool:
        """
        执行事务操作
        
        Args:
            operations: 操作列表，每个操作包含 'sql' 和 'params' 键
            
        Returns:
            事务是否成功
        """
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # 开始事务
            conn.autocommit = False
            
            for operation in operations:
                sql = operation['sql']
                params = operation.get('params')
                cursor.execute(sql, params)
            
            # 提交事务
            conn.commit()
            logger.info("事务执行成功")
            return True
            
        except Exception as e:
            logger.error(f"事务执行失败: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def get_count(self, table: str, where_clause: str = "", params: Optional[Tuple] = None) -> int:
        """
        获取表中记录数量
        
        Args:
            table: 表名
            where_clause: WHERE子句
            params: 查询参数
            
        Returns:
            记录数量
        """
        sql = f"SELECT COUNT(*) FROM {table}"
        if where_clause:
            sql += f" WHERE {where_clause}"
        
        result = self.execute_query_one(sql, params)
        return result[0] if result else 0
    
    def exists(self, table: str, where_clause: str, params: Optional[Tuple] = None) -> bool:
        """
        检查记录是否存在
        
        Args:
            table: 表名
            where_clause: WHERE子句
            params: 查询参数
            
        Returns:
            记录是否存在
        """
        count = self.get_count(table, where_clause, params)
        return count > 0
    
    def get_paginated_results(self, sql: str, params: Optional[Tuple] = None, 
                            page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取分页结果
        
        Args:
            sql: 基础SQL查询语句
            params: 查询参数
            page: 页码（从1开始）
            page_size: 每页大小
            
        Returns:
            包含数据和分页信息的字典
        """
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 获取总数
        count_sql = f"SELECT COUNT(*) FROM ({sql}) as count_table"
        total = self.execute_query_one(count_sql, params)[0]
        
        # 获取分页数据
        paginated_sql = f"{sql} LIMIT {page_size} OFFSET {offset}"
        data = self.execute_query(paginated_sql, params)
        
        # 计算分页信息
        total_pages = (total + page_size - 1) // page_size
        
        return {
            'data': data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
    
    def close_all_connections(self):
        """关闭所有连接（如果需要的话）"""
        # 这里可以添加连接池清理逻辑
        pass
