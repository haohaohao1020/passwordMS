#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志管理模块
提供统一的日志记录功能
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime


def setup_logger():
    """
    配置并返回日志记录器
    
    返回:
        logging.Logger: 配置好的日志记录器
    """
    # 创建日志目录
    log_dir = os.path.join(os.path.expanduser("~"), ".password_manager", "logs")
    os.makedirs(log_dir, exist_ok=True)
    
    # 日志文件名（包含日期
    log_file = os.path.join(log_dir, f"password_manager.log")
    
    # 创建日志记录器
    logger = logging.getLogger("password_manager")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    
    # 如果已经有处理器，先清空
    if logger.handlers:
        logger.handlers.clear()
    
    # 创建格式化器
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # 文件处理器（旋转日志，最多5个文件，每个最多10MB）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # 添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def get_logger():
    """
    获取日志记录器
    
    返回:
        logging.Logger: 日志记录器实例
    """
    return logging.getLogger("password_manager")
