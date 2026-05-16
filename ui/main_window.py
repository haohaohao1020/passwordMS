#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口
密码管理器的主界面，包含所有功能
"""

import time
import uuid
import copy
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QSplitter, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QMessageBox, QDialog,
    QFormLayout, QGroupBox, QCheckBox, QSlider, QSpinBox,
    QFileDialog, QMenu, QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QClipboard, QAction

from utils.logger import get_logger
from utils.helpers import validate_password_strength, generate_password, get_current_timestamp


class MainWindow(QMainWindow):
    """
    主窗口类
    """
    
    def __init__(self, crypto_manager, storage_manager, theme_manager):
        super().__init__()
        
        self.crypto_manager = crypto_manager
        self.storage_manager = storage_manager
        self.theme_manager = theme_manager
        self.logger = get_logger()
        
        # 保存主密码（仅在内存中，退出后清除）
        self.master_password = None
        
        # 数据缓存
        self.decrypted_data = None
        self.password_list = []
        self.filtered_list = []
        self.current_password = None
        self.current_category = "全部"
        
        # 剪贴板定时器
        self.clipboard_timer = QTimer()
        self.clipboard_timer.setSingleShot(True)
        self.clipboard_timer.timeout.connect(self.clear_clipboard)
        
        # 自动锁屏定时器
        self.activity_timer = QTimer()
        self.activity_timer.timeout.connect(self.check_activity)
        self.last_activity_time = time.time()
        
        # 初始化UI
        self.init_ui()
        self.init_tray()
        
        # 加载数据
        self.load_data()
        
        # 启动活动检测
        auto_lock_time = self.storage_manager.get_config("auto_lock_time", 5)
        if auto_lock_time > 0:
            self.activity_timer.start(60000)  # 每分钟检查一次
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("安全密码管理器")
        self.setMinimumSize(1200, 700)
        
        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧导航栏
        left_widget = self.create_navigation_panel()
        splitter.addWidget(left_widget)
        
        # 中间列表区域
        middle_widget = self.create_list_panel()
        splitter.addWidget(middle_widget)
        
        # 右侧详情面板
        right_widget = self.create_detail_panel()
        splitter.addWidget(right_widget)
        
        # 设置分割比例
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setStretchFactor(2, 3)
        
        main_layout.addWidget(splitter)
        
        # 创建菜单栏
        self.create_menu_bar()
    
    def create_navigation_panel(self):
        """创建左侧导航面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        
        # 标题
        title_label = QLabel("密码管理器")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        layout.addSpacing(20)
        
        # 导航按钮
        nav_buttons = [
            ("全部密码", "all"),
            ("密码生成器", "generator"),
            ("安全检测", "security"),
            ("设置", "settings"),
        ]
        
        self.nav_buttons = {}
        for text, key in nav_buttons:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, k=key: self.on_nav_clicked(k))
            self.nav_buttons[key] = btn
            layout.addWidget(btn)
        
        # 默认选中全部密码
        self.nav_buttons["all"].setChecked(True)
        
        layout.addSpacing(20)
        
        # 分类标题
        category_label = QLabel("分类")
        category_font = QFont()
        category_font.setBold(True)
        category_label.setFont(category_font)
        layout.addWidget(category_label)
        
        layout.addSpacing(5)
        
        # 分类列表
        categories = ["全部", "社交", "工作", "理财", "游戏", "其他"]
        self.category_list = QListWidget()
        self.category_list.addItems(categories)
        self.category_list.setCurrentRow(0)
        self.category_list.currentRowChanged.connect(self.on_category_changed)
        layout.addWidget(self.category_list)
        
        layout.addStretch()
        
        # 立即锁定按钮
        lock_btn = QPushButton("立即锁定")
        lock_btn.clicked.connect(self.lock_app)
        layout.addWidget(lock_btn)
        
        return panel
    
    def create_list_panel(self):
        """创建中间列表面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 搜索栏
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索名称、账号、备注...")
        self.search_input.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        
        # 排序选择
        sort_layout = QHBoxLayout()
        sort_layout.addWidget(QLabel("排序:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["创建时间", "名称", "分类", "修改时间"])
        self.sort_combo.currentTextChanged.connect(self.on_sort_changed)
        sort_layout.addWidget(self.sort_combo)
        
        self.sort_order_btn = QPushButton("降序")
        self.sort_order_btn.setCheckable(True)
        self.sort_order_btn.clicked.connect(self.on_sort_order_changed)
        sort_layout.addWidget(self.sort_order_btn)
        
        sort_layout.addStretch()
        layout.addLayout(sort_layout)
        
        # 密码列表
        self.password_table = QTableWidget()
        self.password_table.setColumnCount(4)
        self.password_table.setHorizontalHeaderLabels(["名称", "账号", "分类", "修改时间"])
        self.password_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.password_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.password_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.password_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.password_table.itemSelectionChanged.connect(self.on_password_selected)
        self.password_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.password_table.customContextMenuRequested.connect(self.show_list_context_menu)
        layout.addWidget(self.password_table)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("添加")
        add_btn.clicked.connect(self.add_password)
        btn_layout.addWidget(add_btn)
        
        edit_btn = QPushButton("编辑")
        edit_btn.clicked.connect(self.edit_password)
        btn_layout.addWidget(edit_btn)
        
        delete_btn = QPushButton("删除")
        delete_btn.clicked.connect(self.delete_password)
        btn_layout.addWidget(delete_btn)
        
        layout.addLayout(btn_layout)
        
        return panel
    
    def create_detail_panel(self):
        """创建右侧详情面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("密码详情")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # 详情表单
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # 名称
        self.detail_name = QLineEdit()
        self.detail_name.setReadOnly(True)
        form_layout.addRow("名称:", self.detail_name)
        
        # 账号
        account_layout = QHBoxLayout()
        self.detail_account = QLineEdit()
        self.detail_account.setReadOnly(True)
        copy_account_btn = QPushButton("复制")
        copy_account_btn.setFixedWidth(60)
        copy_account_btn.clicked.connect(self.copy_account)
        account_layout.addWidget(self.detail_account)
        account_layout.addWidget(copy_account_btn)
        form_layout.addRow("账号:", account_layout)
        
        # 密码
        password_layout = QHBoxLayout()
        self.detail_password = QLineEdit()
        self.detail_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.detail_password.setReadOnly(True)
        show_password_btn = QPushButton("显示")
        show_password_btn.setFixedWidth(60)
        show_password_btn.setCheckable(True)
        show_password_btn.clicked.connect(self.toggle_password_visibility)
        copy_password_btn = QPushButton("复制")
        copy_password_btn.setFixedWidth(60)
        copy_password_btn.clicked.connect(self.copy_password)
        password_layout.addWidget(self.detail_password)
        password_layout.addWidget(show_password_btn)
        password_layout.addWidget(copy_password_btn)
        form_layout.addRow("密码:", password_layout)
        
        # 分类
        self.detail_category = QLineEdit()
        self.detail_category.setReadOnly(True)
        form_layout.addRow("分类:", self.detail_category)
        
        # 备注
        self.detail_notes = QTextEdit()
        self.detail_notes.setReadOnly(True)
        self.detail_notes.setMaximumHeight(150)
        form_layout.addRow("备注:", self.detail_notes)
        
        # 创建时间
        self.detail_created = QLineEdit()
        self.detail_created.setReadOnly(True)
        form_layout.addRow("创建时间:", self.detail_created)
        
        # 修改时间
        self.detail_modified = QLineEdit()
        self.detail_modified.setReadOnly(True)
        form_layout.addRow("修改时间:", self.detail_modified)
        
        layout.addLayout(form_layout)
        
        # 密码强度
        strength_group = QGroupBox("密码强度")
        strength_layout = QVBoxLayout()
        self.strength_label = QLabel("未检测")
        self.strength_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        strength_layout.addWidget(self.strength_label)
        strength_group.setLayout(strength_layout)
        layout.addWidget(strength_group)
        
        layout.addStretch()
        
        return panel
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        backup_action = QAction("备份数据", self)
        backup_action.triggered.connect(self.backup_data)
        file_menu.addAction(backup_action)
        
        restore_action = QAction("恢复数据", self)
        restore_action.triggered.connect(self.restore_data)
        file_menu.addAction(restore_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 工具菜单
        tools_menu = menubar.addMenu("工具")
        
        generator_action = QAction("密码生成器", self)
        generator_action.triggered.connect(lambda: self.on_nav_clicked("generator"))
        tools_menu.addAction(generator_action)
        
        security_action = QAction("安全检测", self)
        security_action.triggered.connect(lambda: self.on_nav_clicked("security"))
        tools_menu.addAction(security_action)
        
        # 设置菜单
        settings_menu = menubar.addMenu("设置")
        
        settings_action = QAction("设置", self)
        settings_action.triggered.connect(lambda: self.on_nav_clicked("settings"))
        settings_menu.addAction(settings_action)
        
        theme_menu = settings_menu.addMenu("主题")
        
        light_theme_action = QAction("浅色主题", self)
        light_theme_action.triggered.connect(lambda: self.change_theme("light"))
        theme_menu.addAction(light_theme_action)
        
        dark_theme_action = QAction("深色主题", self)
        dark_theme_action.triggered.connect(lambda: self.change_theme("dark"))
        theme_menu.addAction(dark_theme_action)
    
    def init_tray(self):
        """初始化系统托盘"""
        from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
        from PyQt6.QtGui import QIcon
        
        # 创建托盘图标（使用简单的文本图标）
        self.tray_icon = QSystemTrayIcon(self)
        
        # 创建托盘菜单
        tray_menu = QMenu()
        
        show_action = QAction("显示主窗口", self)
        show_action.triggered.connect(self.showNormal)
        tray_menu.addAction(show_action)
        
        lock_action = QAction("立即锁定", self)
        lock_action.triggered.connect(self.lock_app)
        tray_menu.addAction(lock_action)
        
        tray_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        tray_menu.addAction(exit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.setToolTip("安全密码管理器")
        self.tray_icon.show()
    
    def load_data(self):
        """加载并解密数据"""
        encrypted_data = self.storage_manager.load_encrypted_data()
        
        if encrypted_data is None:
            self.password_list = []
            return
        
        # 解密数据
        password, ok = self.request_master_password()
        if not ok or not password:
            return
        
        self.master_password = password
        
        try:
            self.decrypted_data = self.crypto_manager.decrypt_data(encrypted_data, password)
            self.password_list = self.decrypted_data.get("passwords", [])
            self.refresh_list()
        except Exception as e:
            self.logger.error(f"解密数据失败: {str(e)}")
            QMessageBox.critical(self, "错误", "解密数据失败")
    
    def request_master_password(self):
        """请求主密码"""
        # 这里简化处理，实际应该显示一个对话框
        # 由于登录时已经验证过，这里可以直接返回登录时的密码
        # 但为了安全，应该重新验证
        dialog = QDialog(self)
        dialog.setWindowTitle("验证身份")
        dialog.setMinimumWidth(300)
        
        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()
        
        password_input = QLineEdit()
        password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("请输入主密码:", password_input)
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        result = dialog.exec()
        
        if result == QDialog.DialogCode.Accepted:
            return password_input.text(), True
        return "", False
    
    def save_data(self):
        """保存数据"""
        if self.decrypted_data is None or not self.master_password:
            return False
        
        self.decrypted_data["passwords"] = self.password_list
        encrypted_data = self.crypto_manager.encrypt_data(self.decrypted_data, self.master_password)
        
        return self.storage_manager.save_encrypted_data(encrypted_data)
    
    def refresh_list(self):
        """刷新密码列表"""
        # 检查必要的UI元素是否存在
        if not hasattr(self, 'search_input') or not hasattr(self, 'password_table'):
            return
        
        # 过滤
        search_text = self.search_input.text().lower()
        category = self.current_category
        
        self.filtered_list = []
        for pwd in self.password_list:
            # 分类过滤
            if category != "全部" and pwd.get("category", "其他") != category:
                continue
            
            # 搜索过滤
            if search_text:
                name = pwd.get("name", "").lower()
                account = pwd.get("account", "").lower()
                notes = pwd.get("notes", "").lower()
                
                if search_text not in name and search_text not in account and search_text not in notes:
                    continue
            
            self.filtered_list.append(pwd)
        
        # 排序
        if hasattr(self, 'sort_combo') and hasattr(self, 'sort_order_btn'):
            sort_by = self.sort_combo.currentText()
            sort_desc = self.sort_order_btn.isChecked()
            
            sort_key_map = {
                "名称": "name",
                "分类": "category",
                "创建时间": "created_at",
                "修改时间": "modified_at"
            }
            
            sort_key = sort_key_map.get(sort_by, "modified_at")
            self.filtered_list.sort(key=lambda x: x.get(sort_key, ""), reverse=sort_desc)
        
        # 更新表格
        self.password_table.setRowCount(len(self.filtered_list))
        
        for row, pwd in enumerate(self.filtered_list):
            self.password_table.setItem(row, 0, QTableWidgetItem(pwd.get("name", "")))
            self.password_table.setItem(row, 1, QTableWidgetItem(pwd.get("account", "")))
            self.password_table.setItem(row, 2, QTableWidgetItem(pwd.get("category", "其他")))
            self.password_table.setItem(row, 3, QTableWidgetItem(pwd.get("modified_at", "")))
        
        # 清除当前选择
        self.current_password = None
        self.clear_detail()
    
    def clear_detail(self):
        """清除详情面板"""
        if hasattr(self, 'detail_name'):
            self.detail_name.clear()
        if hasattr(self, 'detail_account'):
            self.detail_account.clear()
        if hasattr(self, 'detail_password'):
            self.detail_password.clear()
        if hasattr(self, 'detail_category'):
            self.detail_category.clear()
        if hasattr(self, 'detail_notes'):
            self.detail_notes.clear()
        if hasattr(self, 'detail_created'):
            self.detail_created.clear()
        if hasattr(self, 'detail_modified'):
            self.detail_modified.clear()
        if hasattr(self, 'strength_label'):
            self.strength_label.setText("未检测")
            self.strength_label.setStyleSheet("")
    
    def on_nav_clicked(self, key):
        """导航按钮点击事件"""
        # 取消其他按钮的选中状态
        for k, btn in self.nav_buttons.items():
            if k != key:
                btn.setChecked(False)
        
        if key == "generator":
            self.show_password_generator()
        elif key == "security":
            self.show_security_check()
        elif key == "settings":
            self.show_settings()
    
    def show_password_generator(self):
        """显示密码生成器"""
        dialog = PasswordGeneratorDialog(self)
        dialog.exec()
    
    def show_security_check(self):
        """显示安全检测"""
        dialog = SecurityCheckDialog(self.password_list, self)
        dialog.exec()
    
    def show_settings(self):
        """显示设置"""
        dialog = SettingsDialog(self.storage_manager, self.theme_manager, self)
        dialog.settings_changed.connect(self.on_settings_changed)
        dialog.exec()
    
    def on_settings_changed(self):
        """设置变更回调"""
        # 重新设置自动锁屏定时器
        auto_lock_time = self.storage_manager.get_config("auto_lock_time", 5)
        if auto_lock_time > 0:
            self.activity_timer.start(60000)
        else:
            self.activity_timer.stop()
    
    def on_category_changed(self, row):
        """分类变更事件"""
        categories = ["全部", "社交", "工作", "理财", "游戏", "其他"]
        self.current_category = categories[row]
        self.refresh_list()
    
    def on_search_changed(self, text):
        """搜索变更事件"""
        self.refresh_list()
    
    def on_sort_changed(self, text):
        """排序变更事件"""
        self.refresh_list()
    
    def on_sort_order_changed(self, checked):
        """排序顺序变更事件"""
        self.sort_order_btn.setText("降序" if checked else "升序")
        self.refresh_list()
    
    def on_password_selected(self):
        """密码选中事件"""
        selected_items = self.password_table.selectedItems()
        if not selected_items:
            self.current_password = None
            self.clear_detail()
            return
        
        row = self.password_table.currentRow()
        if row < 0 or row >= len(self.filtered_list):
            return
        
        self.current_password = self.filtered_list[row]
        self.update_detail()
    
    def update_detail(self):
        """更新详情面板"""
        if not self.current_password:
            return
        
        pwd = self.current_password
        self.detail_name.setText(pwd.get("name", ""))
        self.detail_account.setText(pwd.get("account", ""))
        self.detail_password.setText(pwd.get("password", ""))
        self.detail_category.setText(pwd.get("category", "其他"))
        self.detail_notes.setPlainText(pwd.get("notes", ""))
        self.detail_created.setText(pwd.get("created_at", ""))
        self.detail_modified.setText(pwd.get("modified_at", ""))
        
        # 检测密码强度
        password = pwd.get("password", "")
        if password:
            strength = validate_password_strength(password)
            level_text = {
                "weak": "弱",
                "medium": "中等",
                "strong": "强",
                "very_strong": "非常强"
            }
            level_color = {
                "weak": "color: red; font-weight: bold;",
                "medium": "color: orange; font-weight: bold;",
                "strong": "color: blue; font-weight: bold;",
                "very_strong": "color: green; font-weight: bold;"
            }
            self.strength_label.setText(level_text[strength["level"]])
            self.strength_label.setStyleSheet(level_color[strength["level"]])
        else:
            self.strength_label.setText("无密码")
            self.strength_label.setStyleSheet("color: gray;")
    
    def toggle_password_visibility(self, checked):
        """切换密码显示/隐藏"""
        if not hasattr(self, 'detail_password'):
            return
        
        if checked:
            self.detail_password.setEchoMode(QLineEdit.EchoMode.Normal)
            sender = self.sender()
            if sender:
                sender.setText("隐藏")
        else:
            self.detail_password.setEchoMode(QLineEdit.EchoMode.Password)
            sender = self.sender()
            if sender:
                sender.setText("显示")
    
    def copy_account(self):
        """复制账号"""
        if not self.current_password:
            return
        
        account = self.current_password.get("account", "")
        if account:
            clipboard = self.clipboard()
            clipboard.setText(account)
            
            # 启动自动清空剪贴板
            clear_time = self.storage_manager.get_config("clipboard_clear_time", 30)
            if clear_time > 0:
                self.clipboard_timer.start(clear_time * 1000)
            
            self.show_toast("账号已复制到剪贴板")
    
    def copy_password(self):
        """复制密码"""
        if not self.current_password:
            return
        
        password = self.current_password.get("password", "")
        if password:
            clipboard = self.clipboard()
            clipboard.setText(password)
            
            # 启动自动清空剪贴板
            clear_time = self.storage_manager.get_config("clipboard_clear_time", 30)
            if clear_time > 0:
                self.clipboard_timer.start(clear_time * 1000)
            
            self.show_toast("密码已复制到剪贴板")
    
    def clear_clipboard(self):
        """清空剪贴板"""
        clipboard = self.clipboard()
        clipboard.clear()
        self.show_toast("剪贴板已自动清空")
    
    def show_toast(self, message):
        """显示提示消息"""
        # 简单实现，使用状态栏
        if hasattr(self, 'statusBar') and self.statusBar():
            self.statusBar().showMessage(message, 3000)
    
    def add_password(self):
        """添加密码"""
        dialog = PasswordEditDialog(None, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_password = dialog.get_password_data()
            new_password["id"] = str(uuid.uuid4())
            new_password["created_at"] = get_current_timestamp()
            new_password["modified_at"] = get_current_timestamp()
            
            self.password_list.append(new_password)
            
            if self.save_data():
                self.refresh_list()
                self.show_toast("密码已添加")
            else:
                QMessageBox.critical(self, "错误", "保存失败")
    
    def edit_password(self):
        """编辑密码"""
        if not self.current_password:
            QMessageBox.warning(self, "提示", "请先选择一个密码")
            return
        
        dialog = PasswordEditDialog(self.current_password, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_password_data()
            
            # 更新数据
            for i, pwd in enumerate(self.password_list):
                if pwd.get("id") == self.current_password.get("id"):
                    self.password_list[i].update(updated_data)
                    self.password_list[i]["modified_at"] = get_current_timestamp()
                    break
            
            if self.save_data():
                self.refresh_list()
                self.show_toast("密码已更新")
            else:
                QMessageBox.critical(self, "错误", "保存失败")
    
    def delete_password(self):
        """删除密码"""
        if not self.current_password:
            QMessageBox.warning(self, "提示", "请先选择一个密码")
            return
        
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除密码 '{self.current_password.get('name', '')}' 吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.password_list = [
                pwd for pwd in self.password_list
                if pwd.get("id") != self.current_password.get("id")
            ]
            
            if self.save_data():
                self.refresh_list()
                self.show_toast("密码已删除")
            else:
                QMessageBox.critical(self, "错误", "保存失败")
    
    def show_list_context_menu(self, pos):
        """显示列表右键菜单"""
        item = self.password_table.itemAt(pos)
        if not item:
            return
        
        menu = QMenu(self)
        
        copy_account_action = QAction("复制账号", self)
        copy_account_action.triggered.connect(self.copy_account)
        menu.addAction(copy_account_action)
        
        copy_password_action = QAction("复制密码", self)
        copy_password_action.triggered.connect(self.copy_password)
        menu.addAction(copy_password_action)
        
        menu.addSeparator()
        
        edit_action = QAction("编辑", self)
        edit_action.triggered.connect(self.edit_password)
        menu.addAction(edit_action)
        
        delete_action = QAction("删除", self)
        delete_action.triggered.connect(self.delete_password)
        menu.addAction(delete_action)
        
        menu.exec(self.password_table.mapToGlobal(pos))
    
    def backup_data(self):
        """备份数据"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "备份数据", "", "密码备份文件 (*.pwdbackup)"
        )
        
        if file_path:
            encrypted_data = self.storage_manager.load_encrypted_data()
            if encrypted_data and self.storage_manager.export_backup(file_path, encrypted_data):
                QMessageBox.information(self, "成功", "数据备份成功")
            else:
                QMessageBox.critical(self, "错误", "备份失败")
    
    def restore_data(self):
        """恢复数据"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "恢复数据", "", "密码备份文件 (*.pwdbackup)"
        )
        
        if file_path:
            reply = QMessageBox.question(
                self, "确认恢复",
                "恢复数据将覆盖当前所有数据，确定要继续吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # 验证备份文件密码
                password, ok = self.request_master_password()
                if not ok or not password:
                    return
                
                # 尝试解密备份文件
                try:
                    backup_data = self.storage_manager.import_backup(file_path)
                    if backup_data:
                        if self.crypto_manager.verify_password(backup_data, password):
                            # 保存恢复的数据
                            if self.storage_manager.save_encrypted_data(backup_data):
                                self.master_password = password
                                self.decrypted_data = self.crypto_manager.decrypt_data(backup_data, password)
                                self.password_list = self.decrypted_data.get("passwords", [])
                                self.refresh_list()
                                QMessageBox.information(self, "成功", "数据恢复成功")
                            else:
                                QMessageBox.critical(self, "错误", "保存恢复数据失败")
                        else:
                            QMessageBox.warning(self, "错误", "密码错误，无法恢复备份")
                except Exception as e:
                    self.logger.error(f"恢复失败: {str(e)}")
                    QMessageBox.critical(self, "错误", "恢复失败：备份文件损坏或密码错误")
    
    def change_theme(self, theme):
        """更改主题"""
        self.theme_manager.set_theme(theme)
        self.theme_manager.apply_theme(self.parent())
        self.storage_manager.set_config("theme", theme)
    
    def lock_app(self):
        """锁定应用程序"""
        # 清除主密码
        self.master_password = None
        
        # 隐藏主窗口
        self.hide()
        
        # 显示登录窗口
        from ui.login_window import LoginWindow
        login_window = LoginWindow(
            self.crypto_manager,
            self.storage_manager,
            self.theme_manager,
            is_first_run=False
        )
        
        def on_login_success():
            # 重新加载数据
            self.load_data()
            self.show()
        
        login_window.login_success.connect(on_login_success)
        login_window.exec()
    
    def check_activity(self):
        """检查用户活动，用于自动锁屏"""
        auto_lock_time = self.storage_manager.get_config("auto_lock_time", 5)
        if auto_lock_time <= 0:
            return
        
        if time.time() - self.last_activity_time > auto_lock_time * 60:
            self.lock_app()
    
    def mousePressEvent(self, event):
        """鼠标按下事件，更新活动时间"""
        self.last_activity_time = time.time()
        super().mousePressEvent(event)
    
    def keyPressEvent(self, event):
        """按键事件，更新活动时间"""
        self.last_activity_time = time.time()
        super().keyPressEvent(event)
    
    def closeEvent(self, event):
        """关闭事件"""
        event.ignore()
        self.hide()
        self.show_toast("程序已最小化到系统托盘")


class PasswordEditDialog(QDialog):
    """密码编辑对话框"""
    
    def __init__(self, password_data=None, parent=None):
        super().__init__(parent)
        
        self.password_data = password_data or {}
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("编辑密码" if self.password_data else "添加密码")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # 名称
        self.name_input = QLineEdit()
        self.name_input.setText(self.password_data.get("name", ""))
        form_layout.addRow("名称:", self.name_input)
        
        # 账号
        self.account_input = QLineEdit()
        self.account_input.setText(self.password_data.get("account", ""))
        form_layout.addRow("账号:", self.account_input)
        
        # 密码
        password_layout = QHBoxLayout()
        self.password_input = QLineEdit()
        self.password_input.setText(self.password_data.get("password", ""))
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        
        show_btn = QPushButton("显示")
        show_btn.setCheckable(True)
        show_btn.clicked.connect(self.toggle_password)
        
        gen_btn = QPushButton("生成")
        gen_btn.clicked.connect(self.generate_password)
        
        password_layout.addWidget(self.password_input)
        password_layout.addWidget(show_btn)
        password_layout.addWidget(gen_btn)
        form_layout.addRow("密码:", password_layout)
        
        # 分类
        self.category_input = QComboBox()
        self.category_input.addItems(["社交", "工作", "理财", "游戏", "其他"])
        current_category = self.password_data.get("category", "其他")
        index = self.category_input.findText(current_category)
        if index >= 0:
            self.category_input.setCurrentIndex(index)
        form_layout.addRow("分类:", self.category_input)
        
        # 备注
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(150)
        self.notes_input.setPlainText(self.password_data.get("notes", ""))
        form_layout.addRow("备注:", self.notes_input)
        
        layout.addLayout(form_layout)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("保存")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def toggle_password(self, checked):
        """切换密码显示"""
        if checked:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.sender().setText("隐藏")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.sender().setText("显示")
    
    def generate_password(self):
        """生成密码"""
        dialog = PasswordGeneratorDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.password_input.setText(dialog.generated_password)
    
    def get_password_data(self):
        """获取密码数据"""
        return {
            "name": self.name_input.text().strip(),
            "account": self.account_input.text().strip(),
            "password": self.password_input.text(),
            "category": self.category_input.currentText(),
            "notes": self.notes_input.toPlainText().strip()
        }


class PasswordGeneratorDialog(QDialog):
    """密码生成器对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.generated_password = ""
        self.init_ui()
        self.generate()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("密码生成器")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 生成的密码
        password_layout = QHBoxLayout()
        self.password_display = QLineEdit()
        self.password_display.setEchoMode(QLineEdit.EchoMode.Normal)
        self.password_display.setReadOnly(True)
        
        copy_btn = QPushButton("复制")
        copy_btn.clicked.connect(self.copy_password)
        
        password_layout.addWidget(self.password_display)
        password_layout.addWidget(copy_btn)
        layout.addLayout(password_layout)
        
        # 密码强度
        self.strength_label = QLabel("")
        self.strength_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.strength_label)
        
        layout.addSpacing(10)
        
        # 密码长度
        length_layout = QHBoxLayout()
        length_layout.addWidget(QLabel("密码长度:"))
        self.length_slider = QSlider(Qt.Orientation.Horizontal)
        self.length_slider.setRange(4, 32)
        self.length_slider.setValue(16)
        self.length_slider.valueChanged.connect(self.update_length_label)
        length_layout.addWidget(self.length_slider)
        self.length_label = QLabel("16")
        length_layout.addWidget(self.length_label)
        layout.addLayout(length_layout)
        
        # 字符选项
        options_group = QGroupBox("字符选项")
        options_layout = QVBoxLayout()
        
        self.upper_check = QCheckBox("大写字母 (A-Z)")
        self.upper_check.setChecked(True)
        self.upper_check.clicked.connect(self.generate)
        options_layout.addWidget(self.upper_check)
        
        self.lower_check = QCheckBox("小写字母 (a-z)")
        self.lower_check.setChecked(True)
        self.lower_check.clicked.connect(self.generate)
        options_layout.addWidget(self.lower_check)
        
        self.digit_check = QCheckBox("数字 (0-9)")
        self.digit_check.setChecked(True)
        self.digit_check.clicked.connect(self.generate)
        options_layout.addWidget(self.digit_check)
        
        self.special_check = QCheckBox("特殊符号 (!@#$%...)")
        self.special_check.setChecked(True)
        self.special_check.clicked.connect(self.generate)
        options_layout.addWidget(self.special_check)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        regenerate_btn = QPushButton("重新生成")
        regenerate_btn.clicked.connect(self.generate)
        btn_layout.addWidget(regenerate_btn)
        
        use_btn = QPushButton("使用此密码")
        use_btn.clicked.connect(self.accept)
        btn_layout.addWidget(use_btn)
        
        layout.addLayout(btn_layout)
    
    def update_length_label(self, value):
        """更新长度标签"""
        self.length_label.setText(str(value))
        self.generate()
    
    def generate(self):
        """生成密码"""
        length = self.length_slider.value()
        use_upper = self.upper_check.isChecked()
        use_lower = self.lower_check.isChecked()
        use_digits = self.digit_check.isChecked()
        use_special = self.special_check.isChecked()
        
        self.generated_password = generate_password(
            length, use_upper, use_lower, use_digits, use_special
        )
        self.password_display.setText(self.generated_password)
        
        # 更新强度
        strength = validate_password_strength(self.generated_password)
        level_text = {
            "weak": "弱",
            "medium": "中等",
            "strong": "强",
            "very_strong": "非常强"
        }
        level_color = {
            "weak": "color: red; font-weight: bold;",
            "medium": "color: orange; font-weight: bold;",
            "strong": "color: blue; font-weight: bold;",
            "very_strong": "color: green; font-weight: bold;"
        }
        self.strength_label.setText(f"密码强度: {level_text[strength['level']]}")
        self.strength_label.setStyleSheet(level_color[strength["level"]])
    
    def copy_password(self):
        """复制密码"""
        if self.generated_password:
            from PyQt6.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            clipboard.setText(self.generated_password)


class SecurityCheckDialog(QDialog):
    """安全检测对话框"""
    
    def __init__(self, password_list, parent=None):
        super().__init__(parent)
        self.password_list = password_list
        self.init_ui()
        self.run_check()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("安全检测")
        self.setMinimumWidth(600)
        self.setMinimumHeight(500)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 选项卡
        self.tab_widget = QTabWidget()
        
        # 弱密码检测
        self.weak_table = QTableWidget()
        self.weak_table.setColumnCount(3)
        self.weak_table.setHorizontalHeaderLabels(["名称", "账号", "问题"])
        self.weak_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tab_widget.addTab(self.weak_table, "弱密码检测")
        
        # 重复密码检测
        self.duplicate_table = QTableWidget()
        self.duplicate_table.setColumnCount(3)
        self.duplicate_table.setHorizontalHeaderLabels(["密码", "使用次数", "相关账号"])
        self.duplicate_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tab_widget.addTab(self.duplicate_table, "重复密码检测")
        
        layout.addWidget(self.tab_widget)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
    
    def run_check(self):
        """运行安全检测"""
        # 检测弱密码
        weak_passwords = []
        for pwd in self.password_list:
            password = pwd.get("password", "")
            if password:
                strength = validate_password_strength(password)
                if strength["level"] in ["weak", "medium"]:
                    issues = "；".join(strength["issues"]) if strength["issues"] else "强度不足"
                    weak_passwords.append({
                        "name": pwd.get("name", ""),
                        "account": pwd.get("account", ""),
                        "issue": issues
                    })
        
        self.weak_table.setRowCount(len(weak_passwords))
        for row, item in enumerate(weak_passwords):
            self.weak_table.setItem(row, 0, QTableWidgetItem(item["name"]))
            self.weak_table.setItem(row, 1, QTableWidgetItem(item["account"]))
            self.weak_table.setItem(row, 2, QTableWidgetItem(item["issue"]))
        
        # 检测重复密码
        password_counts = {}
        for pwd in self.password_list:
            password = pwd.get("password", "")
            if password:
                if password not in password_counts:
                    password_counts[password] = {"count": 0, "accounts": []}
                password_counts[password]["count"] += 1
                password_counts[password]["accounts"].append(pwd.get("name", ""))
        
        duplicates = [
            {"password": pwd, "count": data["count"], "accounts": "、".join(data["accounts"])}
            for pwd, data in password_counts.items()
            if data["count"] > 1
        ]
        
        self.duplicate_table.setRowCount(len(duplicates))
        for row, item in enumerate(duplicates):
            self.duplicate_table.setItem(row, 0, QTableWidgetItem("*" * 8))
            self.duplicate_table.setItem(row, 1, QTableWidgetItem(str(item["count"])))
            self.duplicate_table.setItem(row, 2, QTableWidgetItem(item["accounts"]))


class SettingsDialog(QDialog):
    """设置对话框"""
    
    settings_changed = pyqtSignal()
    
    def __init__(self, storage_manager, theme_manager, parent=None):
        super().__init__(parent)
        self.storage_manager = storage_manager
        self.theme_manager = theme_manager
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("设置")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 主题设置
        theme_group = QGroupBox("主题设置")
        theme_layout = QHBoxLayout()
        
        self.light_theme_radio = QPushButton("浅色主题")
        self.light_theme_radio.setCheckable(True)
        self.dark_theme_radio = QPushButton("深色主题")
        self.dark_theme_radio.setCheckable(True)
        
        current_theme = self.storage_manager.get_config("theme", "light")
        if current_theme == "dark":
            self.dark_theme_radio.setChecked(True)
        else:
            self.light_theme_radio.setChecked(True)
        
        self.light_theme_radio.clicked.connect(lambda: self.set_theme("light"))
        self.dark_theme_radio.clicked.connect(lambda: self.set_theme("dark"))
        
        theme_layout.addWidget(self.light_theme_radio)
        theme_layout.addWidget(self.dark_theme_radio)
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        # 安全设置
        security_group = QGroupBox("安全设置")
        security_layout = QFormLayout()
        
        # 自动锁屏
        lock_layout = QHBoxLayout()
        self.auto_lock_spin = QSpinBox()
        self.auto_lock_spin.setRange(0, 60)
        self.auto_lock_spin.setValue(self.storage_manager.get_config("auto_lock_time", 5))
        self.auto_lock_spin.setSuffix(" 分钟")
        lock_layout.addWidget(self.auto_lock_spin)
        lock_layout.addWidget(QLabel("(0表示不自动锁定)"))
        security_layout.addRow("自动锁定时间:", lock_layout)
        
        # 剪贴板自动清空
        clipboard_layout = QHBoxLayout()
        self.clipboard_spin = QSpinBox()
        self.clipboard_spin.setRange(0, 300)
        self.clipboard_spin.setValue(self.storage_manager.get_config("clipboard_clear_time", 30))
        self.clipboard_spin.setSuffix(" 秒")
        clipboard_layout.addWidget(self.clipboard_spin)
        clipboard_layout.addWidget(QLabel("(0表示不自动清空)"))
        security_layout.addRow("剪贴板自动清空:", clipboard_layout)
        
        security_group.setLayout(security_layout)
        layout.addWidget(security_group)
        
        # 安全问题设置
        question_group = QGroupBox("安全问题")
        question_layout = QFormLayout()
        
        current_question = self.storage_manager.get_config("security_question", "")
        self.question_display = QLabel(current_question if current_question else "未设置")
        question_layout.addRow("当前问题:", self.question_display)
        
        change_question_btn = QPushButton("修改安全问题")
        change_question_btn.clicked.connect(self.change_security_question)
        question_layout.addRow("", change_question_btn)
        
        question_group.setLayout(question_layout)
        layout.addWidget(question_group)
        
        # 修改主密码
        password_group = QGroupBox("主密码")
        password_layout = QVBoxLayout()
        
        change_password_btn = QPushButton("修改主密码")
        change_password_btn.clicked.connect(self.change_master_password)
        password_layout.addWidget(change_password_btn)
        
        password_group.setLayout(password_layout)
        layout.addWidget(password_group)
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = QPushButton("保存设置")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def set_theme(self, theme):
        """设置主题"""
        if theme == "light":
            self.light_theme_radio.setChecked(True)
            self.dark_theme_radio.setChecked(False)
        else:
            self.light_theme_radio.setChecked(False)
            self.dark_theme_radio.setChecked(True)
    
    def change_security_question(self):
        """修改安全问题"""
        dialog = QDialog(self)
        dialog.setWindowTitle("修改安全问题")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()
        
        question_combo = QComboBox()
        question_combo.addItems([
            "我出生的城市？",
            "我小学的名称？",
            "我母亲的名字？",
            "我父亲的名字？",
            "我的第一只宠物名字？",
            "自定义问题..."
        ])
        form_layout.addRow("安全问题:", question_combo)
        
        custom_question_input = QLineEdit()
        custom_question_input.hide()
        form_layout.addRow("自定义问题:", custom_question_input)
        
        answer_input = QLineEdit()
        answer_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("答案:", answer_input)
        
        def on_question_changed(text):
            if text == "自定义问题...":
                custom_question_input.show()
            else:
                custom_question_input.hide()
        
        question_combo.currentTextChanged.connect(on_question_changed)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            question = question_combo.currentText()
            if question == "自定义问题...":
                question = custom_question_input.text().strip()
            
            answer = answer_input.text().strip()
            
            if not question or not answer:
                QMessageBox.warning(self, "提示", "问题和答案不能为空")
                return
            
            # 哈希答案
            from core.crypto import CryptoManager
            crypto = CryptoManager()
            answer_hash, answer_salt = crypto.hash_password_simple(answer)
            
            self.storage_manager.set_config("security_question", question)
            self.storage_manager.set_config("security_answer_hash", answer_hash)
            self.storage_manager.set_config("security_answer_salt", answer_salt)
            
            self.question_display.setText(question)
            QMessageBox.information(self, "成功", "安全问题已更新")
    
    def change_master_password(self):
        """修改主密码"""
        # 这里需要重新实现主密码修改逻辑
        QMessageBox.information(self, "提示", "主密码修改功能需要重新验证当前密码并重新加密所有数据。\n\n由于安全考虑，请导出备份后重新创建数据库。")
    
    def save_settings(self):
        """保存设置"""
        # 保存主题
        theme = "dark" if self.dark_theme_radio.isChecked() else "light"
        self.storage_manager.set_config("theme", theme)
        self.theme_manager.set_theme(theme)
        
        # 保存自动锁定时间
        self.storage_manager.set_config("auto_lock_time", self.auto_lock_spin.value())
        
        # 保存剪贴板自动清空时间
        self.storage_manager.set_config("clipboard_clear_time", self.clipboard_spin.value())
        
        self.settings_changed.emit()
        QMessageBox.information(self, "成功", "设置已保存")
        self.accept()
