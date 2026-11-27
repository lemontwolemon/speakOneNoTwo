#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户数据访问对象 (UserDAO)
专门处理用户相关的数据库操作
"""

from dao.base_dao import BaseDAO
from config import Config
from typing import List, Tuple, Optional, Dict, Any

class UserDAO(BaseDAO):
    """用户数据访问对象"""
    
    def __init__(self, host=None, user=None, password=None, database=None, charset=None):
        super().__init__(
            host or Config.DB_HOST,
            user or Config.DB_USER,
            Config.DB_PASSWORD if password is None else password,
            database or Config.DB_NAME,
            charset or Config.DB_CHARSET,
        )
    
    
    def create_user(self, nickname: str,id: str, **kwargs) -> int:
        """
        创建新用户
        
        Args:
            nickname: 用户名
            **kwargs: 其他用户字段
            
        Returns:
            新创建用户的ID
        """
        # 构建字段和值
        fields = ['nickname','id'] + list(kwargs.keys())
        placeholders = ['%s'] * len(fields)
        
        sql = f"INSERT INTO user ({', '.join(fields)}) VALUES ({', '.join(placeholders)})"
        params = (nickname,id) + tuple(kwargs.values())
        
        self.execute_update(sql, params)
        
        # 获取新创建用户的ID
        return self.get_last_insert_id()
    
    def get_last_insert_id(self) -> int:
        """获取最后插入记录的ID"""
        result = self.execute_query_one("SELECT LAST_INSERT_ID()")
        return result[0] if result else 0
    
    def bind_spouse(self, id, spouseId, coupleId):
        """双向绑定配偶关系并设置coupleId"""
        sql = "UPDATE user SET spouseId = %s, coupleId = %s WHERE id = %s"
        # 将当前用户的spouseId和coupleId设置为传入的值
        params1 = (spouseId, coupleId, id)
        self.execute_update(sql, params1)
        
        # 将传入的spouseId用户的spouseId和coupleId设置为当前用户的值
        params2 = (id, coupleId, spouseId)
        self.execute_update(sql, params2)
    
    def create_couple_record(self, coupleId, inviterId, inviteeId, loveDate, createTime):
        """创建couple记录"""
        sql = "INSERT INTO couple (coupleId, inviterId, inviteeId, loveDate, createTime) VALUES (%s, %s, %s, %s, %s)"
        params = (coupleId, inviterId, inviteeId, loveDate, createTime)
        return self.execute_update(sql, params)
