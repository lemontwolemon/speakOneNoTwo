#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库服务模块
提供数据库连接和操作的统一入口
"""

import logging
from dao.base_dao import BaseDAO
from dao.user_dao import UserDAO
from config import Config, config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseService:
    """数据库服务类，整合各种数据访问对象"""
    
    def __init__(self, host=None, user=None, password=None, database=None, charset=None,
                 config_name='default'):
        """
        初始化数据库服务

        参数留空时从配置（环境变量 / .env）读取，不在代码里保留任何凭据。

        Args:
            host: 数据库主机地址
            user: 数据库用户名
            password: 数据库密码
            database: 数据库名称
            charset: 字符集
            config_name: 配置名称 (development, production, testing, default)
        """
        cfg = config[config_name]

        host = host or cfg.DB_HOST
        user = user or cfg.DB_USER
        password = cfg.DB_PASSWORD if password is None else password
        database = database or cfg.DB_NAME
        charset = charset or cfg.DB_CHARSET

        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.charset = charset
        
        # 初始化各种数据访问对象
        self.base_dao = BaseDAO(host, user, password, database, charset)
        self.user_dao = UserDAO(host, user, password, database, charset)
    
    # 基础数据库操作方法（委托给 BaseDAO）
    def execute_query_one(self, sql, params=None):
        """执行查询语句，返回单条记录"""
        return self.base_dao.execute_query_one(sql, params)
    
    def execute_update(self, sql, params=None):
        """执行更新语句"""
        return self.base_dao.execute_update(sql, params)
    
    # 用户相关操作方法（委托给 UserDAO）
    def create_user(self, nickname, id, **kwargs):
        """创建新用户"""
        return self.user_dao.create_user(nickname, id, **kwargs)
    
    def bind_spouse(self, id, spouseId, coupleId):
        """双向绑定配偶关系并设置coupleId"""
        return self.user_dao.bind_spouse(id, spouseId, coupleId)
    
    def create_couple_record(self, coupleId, inviterId, inviteeId, loveDate, createTime):
        """创建couple记录"""
        return self.user_dao.create_couple_record(coupleId, inviterId, inviteeId, loveDate, createTime)
    

# 创建全局数据库服务实例
db_service = DatabaseService()
