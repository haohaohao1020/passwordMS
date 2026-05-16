#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主题管理模块
提供深色/浅色主题切换功能
"""

from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt


class ThemeManager:
    """
    主题管理器类
    管理应用程序的深色/浅色主题
    """
    
    def __init__(self):
        """
        初始化主题管理器
        """
        self.current_theme = "light"  # 默认浅色主题
        
        # 定义浅色主题颜色
        self.light_colors = {
            "window": QColor(250, 250, 250),
            "window_text": QColor(50, 50, 50),
            "base": QColor(255, 255, 255),
            "alternate_base": QColor(245, 245, 245),
            "text": QColor(30, 30, 30),
            "button": QColor(240, 240, 240),
            "button_text": QColor(50, 50, 50),
            "bright_text": QColor(0, 0, 0),
            "highlight": QColor(42, 130, 218),
            "highlighted_text": QColor(255, 255, 255),
            "link": QColor(0, 102, 204),
            "link_visited": QColor(153, 51, 153),
            "tooltip_base": QColor(255, 255, 220),
            "tooltip_text": QColor(0, 0, 0),
            "shadow": QColor(200, 200, 200),
            "border": QColor(200, 200, 200),
            "sidebar": QColor(240, 240, 240),
            "sidebar_text": QColor(60, 60, 60),
            "sidebar_selected": QColor(42, 130, 218),
            "sidebar_selected_text": QColor(255, 255, 255),
            "danger": QColor(220, 53, 69),
            "success": QColor(40, 167, 69),
            "warning": QColor(255, 193, 7),
            "info": QColor(23, 162, 184),
        }
        
        # 定义深色主题颜色
        self.dark_colors = {
            "window": QColor(30, 30, 30),
            "window_text": QColor(220, 220, 220),
            "base": QColor(35, 35, 35),
            "alternate_base": QColor(45, 45, 45),
            "text": QColor(230, 230, 230),
            "button": QColor(50, 50, 50),
            "button_text": QColor(220, 220, 220),
            "bright_text": QColor(255, 255, 255),
            "highlight": QColor(42, 130, 218),
            "highlighted_text": QColor(255, 255, 255),
            "link": QColor(100, 181, 246),
            "link_visited": QColor(180, 130, 220),
            "tooltip_base": QColor(60, 60, 60),
            "tooltip_text": QColor(255, 255, 255),
            "shadow": QColor(0, 0, 0),
            "border": QColor(70, 70, 70),
            "sidebar": QColor(35, 35, 35),
            "sidebar_text": QColor(200, 200, 200),
            "sidebar_selected": QColor(42, 130, 218),
            "sidebar_selected_text": QColor(255, 255, 255),
            "danger": QColor(220, 53, 69),
            "success": QColor(40, 167, 69),
            "warning": QColor(255, 193, 7),
            "info": QColor(23, 162, 184),
        }
    
    def set_theme(self, theme_name):
        """
        设置主题
        
        参数:
            theme_name (str): 主题名称，"light" 或 "dark"
        """
        if theme_name in ["light", "dark"]:
            self.current_theme = theme_name
    
    def get_theme(self):
        """
        获取当前主题
        
        返回:
            str: 当前主题名称
        """
        return self.current_theme
    
    def get_colors(self):
        """
        获取当前主题的颜色配置
        
        返回:
            dict: 颜色配置字典
        """
        if self.current_theme == "dark":
            return self.dark_colors
        return self.light_colors
    
    def apply_theme(self, app):
        """
        应用主题到应用程序
        
        参数:
            app (QApplication): Qt 应用程序实例
        """
        palette = QPalette()
        colors = self.get_colors()
        
        # 设置各个颜色角色
        palette.setColor(QPalette.ColorRole.Window, colors["window"])
        palette.setColor(QPalette.ColorRole.WindowText, colors["window_text"])
        palette.setColor(QPalette.ColorRole.Base, colors["base"])
        palette.setColor(QPalette.ColorRole.AlternateBase, colors["alternate_base"])
        palette.setColor(QPalette.ColorRole.Text, colors["text"])
        palette.setColor(QPalette.ColorRole.Button, colors["button"])
        palette.setColor(QPalette.ColorRole.ButtonText, colors["button_text"])
        palette.setColor(QPalette.ColorRole.BrightText, colors["bright_text"])
        palette.setColor(QPalette.ColorRole.Highlight, colors["highlight"])
        palette.setColor(QPalette.ColorRole.HighlightedText, colors["highlighted_text"])
        palette.setColor(QPalette.ColorRole.Link, colors["link"])
        palette.setColor(QPalette.ColorRole.LinkVisited, colors["link_visited"])
        palette.setColor(QPalette.ColorRole.ToolTipBase, colors["tooltip_base"])
        palette.setColor(QPalette.ColorRole.ToolTipText, colors["tooltip_text"])
        palette.setColor(QPalette.ColorRole.Shadow, colors["shadow"])
        
        # 设置禁用状态的颜色
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, 
                       colors["window_text"].darker(150))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, 
                       colors["text"].darker(150))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, 
                       colors["button_text"].darker(150))
        
        # 应用调色板
        app.setPalette(palette)
        
        # 应用样式表
        app.setStyleSheet(self.get_stylesheet())
    
    def get_stylesheet(self):
        """
        获取主题样式表
        
        返回:
            str: Qt 样式表
        """
        colors = self.get_colors()
        
        if self.current_theme == "dark":
            return f"""
                QMainWindow, QDialog {{
                    background-color: {colors['window'].name()};
                    color: {colors['window_text'].name()};
                }}
                QWidget {{
                    color: {colors['text'].name()};
                }}
                QPushButton {{
                    background-color: {colors['button'].name()};
                    color: {colors['button_text'].name()};
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    padding: 8px 16px;
                    font-size: 13px;
                }}
                QPushButton:hover {{
                    background-color: {colors['highlight'].name()};
                    color: {colors['highlighted_text'].name()};
                }}
                QPushButton:pressed {{
                    background-color: {colors['highlight'].darker(120).name()};
                }}
                QLineEdit, QTextEdit, QComboBox {{
                    background-color: {colors['base'].name()};
                    color: {colors['text'].name()};
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    padding: 6px;
                    font-size: 13px;
                }}
                QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                    border-color: {colors['highlight'].name()};
                }}
                QListWidget, QTreeWidget, QTableWidget {{
                    background-color: {colors['base'].name()};
                    color: {colors['text'].name()};
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    selection-background-color: {colors['highlight'].name()};
                    selection-color: {colors['highlighted_text'].name()};
                }}
                QTabWidget::pane {{
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                }}
                QTabBar::tab {{
                    background-color: {colors['button'].name()};
                    color: {colors['button_text'].name()};
                    padding: 8px 16px;
                    border-top-left-radius: 5px;
                    border-top-right-radius: 5px;
                    margin-right: 2px;
                }}
                QTabBar::tab:selected {{
                    background-color: {colors['highlight'].name()};
                    color: {colors['highlighted_text'].name()};
                }}
                QScrollBar:vertical {{
                    background-color: {colors['alternate_base'].name()};
                    width: 12px;
                    border-radius: 6px;
                }}
                QScrollBar::handle:vertical {{
                    background-color: {colors['border'].name()};
                    border-radius: 6px;
                    min-height: 30px;
                }}
                QScrollBar::handle:vertical:hover {{
                    background-color: {colors['highlight'].name()};
                }}
                QScrollBar:horizontal {{
                    background-color: {colors['alternate_base'].name()};
                    height: 12px;
                    border-radius: 6px;
                }}
                QScrollBar::handle:horizontal {{
                    background-color: {colors['border'].name()};
                    border-radius: 6px;
                    min-width: 30px;
                }}
                QScrollBar::handle:horizontal:hover {{
                    background-color: {colors['highlight'].name()};
                }}
                QGroupBox {{
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    margin-top: 10px;
                    padding-top: 10px;
                    font-weight: bold;
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px;
                }}
                QLabel {{
                    color: {colors['text'].name()};
                    font-size: 13px;
                }}
                QCheckBox {{
                    color: {colors['text'].name()};
                    spacing: 8px;
                }}
                QSlider::groove:horizontal {{
                    height: 6px;
                    background-color: {colors['border'].name()};
                    border-radius: 3px;
                }}
                QSlider::handle:horizontal {{
                    width: 18px;
                    height: 18px;
                    margin: -6px 0;
                    border-radius: 9px;
                    background-color: {colors['highlight'].name()};
                }}
            """
        else:
            return f"""
                QMainWindow, QDialog {{
                    background-color: {colors['window'].name()};
                    color: {colors['window_text'].name()};
                }}
                QWidget {{
                    color: {colors['text'].name()};
                }}
                QPushButton {{
                    background-color: {colors['button'].name()};
                    color: {colors['button_text'].name()};
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    padding: 8px 16px;
                    font-size: 13px;
                }}
                QPushButton:hover {{
                    background-color: {colors['highlight'].name()};
                    color: {colors['highlighted_text'].name()};
                }}
                QPushButton:pressed {{
                    background-color: {colors['highlight'].darker(120).name()};
                }}
                QLineEdit, QTextEdit, QComboBox {{
                    background-color: {colors['base'].name()};
                    color: {colors['text'].name()};
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    padding: 6px;
                    font-size: 13px;
                }}
                QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                    border-color: {colors['highlight'].name()};
                }}
                QListWidget, QTreeWidget, QTableWidget {{
                    background-color: {colors['base'].name()};
                    color: {colors['text'].name()};
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    selection-background-color: {colors['highlight'].name()};
                    selection-color: {colors['highlighted_text'].name()};
                }}
                QTabWidget::pane {{
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                }}
                QTabBar::tab {{
                    background-color: {colors['button'].name()};
                    color: {colors['button_text'].name()};
                    padding: 8px 16px;
                    border-top-left-radius: 5px;
                    border-top-right-radius: 5px;
                    margin-right: 2px;
                }}
                QTabBar::tab:selected {{
                    background-color: {colors['highlight'].name()};
                    color: {colors['highlighted_text'].name()};
                }}
                QScrollBar:vertical {{
                    background-color: {colors['alternate_base'].name()};
                    width: 12px;
                    border-radius: 6px;
                }}
                QScrollBar::handle:vertical {{
                    background-color: {colors['border'].name()};
                    border-radius: 6px;
                    min-height: 30px;
                }}
                QScrollBar::handle:vertical:hover {{
                    background-color: {colors['highlight'].name()};
                }}
                QScrollBar:horizontal {{
                    background-color: {colors['alternate_base'].name()};
                    height: 12px;
                    border-radius: 6px;
                }}
                QScrollBar::handle:horizontal {{
                    background-color: {colors['border'].name()};
                    border-radius: 6px;
                    min-width: 30px;
                }}
                QScrollBar::handle:horizontal:hover {{
                    background-color: {colors['highlight'].name()};
                }}
                QGroupBox {{
                    border: 1px solid {colors['border'].name()};
                    border-radius: 5px;
                    margin-top: 10px;
                    padding-top: 10px;
                    font-weight: bold;
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px;
                }}
                QLabel {{
                    color: {colors['text'].name()};
                    font-size: 13px;
                }}
                QCheckBox {{
                    color: {colors['text'].name()};
                    spacing: 8px;
                }}
                QSlider::groove:horizontal {{
                    height: 6px;
                    background-color: {colors['border'].name()};
                    border-radius: 3px;
                }}
                QSlider::handle:horizontal {{
                    width: 18px;
                    height: 18px;
                    margin: -6px 0;
                    border-radius: 9px;
                    background-color: {colors['highlight'].name()};
                }}
            """
