#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
密码管理器 - 主入口文件
本地加密密码管理器，采用 AES-256 加密，纯本地运行
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

# 导入自定义模块
from utils.logger import setup_logger
from utils.theme import ThemeManager
from core.crypto import CryptoManager
from core.storage import StorageManager
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main():
    """
    程序主入口函数
    """
    # 启用高DPI缩放
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    # 创建应用实例
    app = QApplication(sys.argv)
    app.setApplicationName("安全密码管理器")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("PasswordManager")
    
    # 设置日志
    logger = setup_logger()
    logger.info("程序启动")
    
    try:
        # 初始化核心管理器
        crypto_manager = CryptoManager()
        storage_manager = StorageManager()
        theme_manager = ThemeManager()
        
        # 检查是否已设置主密码
        if storage_manager.is_first_run():
            # 首次运行，显示创建主密码界面
            login_window = LoginWindow(crypto_manager, storage_manager, theme_manager, is_first_run=True)
        else:
            # 已设置主密码，显示登录界面
            login_window = LoginWindow(crypto_manager, storage_manager, theme_manager, is_first_run=False)
        
        # 应用主题
        theme_manager.apply_theme(app)
        
        # 显示登录窗口
        login_window.show()
        
        # 登录成功后显示主窗口
        def on_login_success():
            main_window = MainWindow(crypto_manager, storage_manager, theme_manager)
            main_window.show()
            login_window.close()
        
        login_window.login_success.connect(on_login_success)
        
        # 运行应用
        sys.exit(app.exec())
        
    except Exception as e:
        logger.critical(f"程序启动失败: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
