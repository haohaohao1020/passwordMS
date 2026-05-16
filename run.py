#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
密码管理器启动脚本
用于测试运行
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("正在启动安全密码管理器...")
print("如果遇到模块导入错误，请确保已安装所有依赖：")
print("  pip install -r requirements.txt")
print("")

try:
    from PyQt6.QtWidgets import QApplication
    print("✓ PyQt6 导入成功")
except ImportError as e:
    print(f"✗ PyQt6 导入失败: {e}")
    print("请运行: pip install PyQt6")
    sys.exit(1)

try:
    from Crypto.Cipher import AES
    print("✓ pycryptodome 导入成功")
except ImportError as e:
    print(f"✗ pycryptodome 导入失败: {e}")
    print("请运行: pip install pycryptodome")
    sys.exit(1)

print("")
print("所有依赖检查通过，正在启动主程序...")
print("")

# 运行主程序
from main import main
main()
