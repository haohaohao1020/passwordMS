#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据存储模块
管理加密数据的本地存储和配置管理
"""

import os
import json
import shutil
from datetime import datetime
from utils.logger import get_logger


class StorageManager:
    """
    存储管理器类
    管理应用程序的数据存储
    """
    
    def __init__(self):
        """
        初始化存储管理器
        """
        self.logger = get_logger()
        
        # 数据存储目录
        self.app_dir = os.path.join(os.path.expanduser("~"), ".password_manager")
        self.data_file = os.path.join(self.app_dir, "data.pwd")
        self.config_file = os.path.join(self.app_dir, "config.json")
        self.backup_dir = os.path.join(self.app_dir, "backups")
        
        # 确保目录存在
        self._ensure_directories()
        
        # 缓存配置
        self._config = None
    
    def _ensure_directories(self):
        """
        确保所有必要的目录存在
        """
        try:
            os.makedirs(self.app_dir, exist_ok=True)
            os.makedirs(self.backup_dir, exist_ok=True)
        except Exception as e:
            self.logger.error(f"创建目录失败: {str(e)}", exc_info=True)
    
    def is_first_run(self):
        """
        检查是否为首次运行
        
        返回:
            bool: 是否为首次运行
        """
        # 如果数据文件不存在，认为是首次运行
        return not os.path.exists(self.data_file)
    
    def save_encrypted_data(self, encrypted_data):
        """
        保存加密数据到文件
        
        参数:
            encrypted_data (dict): 加密数据
            
        返回:
            bool: 是否保存成功
        """
        try:
            # 先备份现有文件
            if os.path.exists(self.data_file):
                backup_file = os.path.join(
                    self.backup_dir,
                    f"data_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pwd"
                )
                shutil.copy2(self.data_file, backup_file)
                
                # 只保留最近 10 个备份
                backups = sorted([f for f in os.listdir(self.backup_dir) if f.startswith("data_backup_")])
                for old_backup in backups[:-10]:
                    try:
                        os.remove(os.path.join(self.backup_dir, old_backup))
                    except:
                        pass
            
            # 写入新数据
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(encrypted_data, f, ensure_ascii=False, indent=2)
            
            self.logger.info("数据保存成功")
            return True
            
        except Exception as e:
            self.logger.error(f"保存数据失败: {str(e)}", exc_info=True)
            return False
    
    def load_encrypted_data(self):
        """
        从文件加载加密数据
        
        返回:
            dict: 加密数据，失败返回 None
        """
        try:
            if not os.path.exists(self.data_file):
                self.logger.warning("数据文件不存在")
                return None
            
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return data
            
        except Exception as e:
            self.logger.error(f"加载数据失败: {str(e)}", exc_info=True)
            return None
    
    def save_config(self, config):
        """
        保存配置
        
        参数:
            config (dict): 配置字典
            
        返回:
            bool: 是否保存成功
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            self._config = config
            self.logger.info("配置保存成功")
            return True
            
        except Exception as e:
            self.logger.error(f"保存配置失败: {str(e)}", exc_info=True)
            return False
    
    def load_config(self):
        """
        加载配置
        
        返回:
            dict: 配置字典
        """
        try:
            if not os.path.exists(self.config_file):
                # 返回默认配置
                return self._get_default_config()
            
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # 合并默认配置
            default_config = self._get_default_config()
            default_config.update(config)
            
            self._config = default_config
            return default_config
            
        except Exception as e:
            self.logger.error(f"加载配置失败: {str(e)}", exc_info=True)
            return self._get_default_config()
    
    def _get_default_config(self):
        """
        获取默认配置
        
        返回:
            dict: 默认配置
        """
        return {
            "theme": "light",
            "auto_lock_time": 5,  # 分钟
            "clipboard_clear_time": 30,  # 秒
            "security_question": None,
            "security_answer_hash": None,
            "security_answer_salt": None,
            "failed_attempts": 0,
            "lock_until": None,
            "startup_autostart": False
        }
    
    def get_config(self, key, default=None):
        """
        获取配置项
        
        参数:
            key (str): 配置键
            default: 默认值
            
        返回:
            配置值
        """
        if self._config is None:
            self._config = self.load_config()
        
        return self._config.get(key, default)
    
    def set_config(self, key, value):
        """
        设置配置项
        
        参数:
            key (str): 配置键
            value: 配置值
            
        返回:
            bool: 是否成功
        """
        if self._config is None:
            self._config = self.load_config()
        
        self._config[key] = value
        return self.save_config(self._config)
    
    def export_backup(self, backup_path, encrypted_data):
        """
        导出备份文件
        
        参数:
            backup_path (str): 备份文件路径
            encrypted_data (dict): 加密数据
            
        返回:
            bool: 是否成功
        """
        try:
            with open(backup_path, 'w', encoding='utf-8') as f:
                json.dump(encrypted_data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"备份导出成功: {backup_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"导出备份失败: {str(e)}", exc_info=True)
            return False
    
    def import_backup(self, backup_path):
        """
        导入备份文件
        
        参数:
            backup_path (str): 备份文件路径
            
        返回:
            dict: 加密数据，失败返回 None
        """
        try:
            with open(backup_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.logger.info(f"备份导入成功: {backup_path}")
            return data
            
        except Exception as e:
            self.logger.error(f"导入备份失败: {str(e)}", exc_info=True)
            return None
    
    def get_data_file_path(self):
        """
        获取数据文件路径
        
        返回:
            str: 数据文件路径
        """
        return self.data_file
    
    def get_app_dir(self):
        """
        获取应用程序目录
        
        返回:
            str: 应用程序目录路径
        """
        return self.app_dir
