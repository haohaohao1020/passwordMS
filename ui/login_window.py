#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
登录窗口
提供主密码登录、首次创建主密码、密码找回功能
"""

import time
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QGroupBox, QFormLayout, QComboBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont

from utils.logger import get_logger
from utils.helpers import validate_master_password, validate_password_strength


class LoginWindow(QDialog):
    """
    登录窗口类
    """
    
    login_success = pyqtSignal()
    
    def __init__(self, crypto_manager, storage_manager, theme_manager, is_first_run=False):
        """
        初始化登录窗口
        
        参数:
            crypto_manager: 加密管理器实例
            storage_manager: 存储管理器实例
            theme_manager: 主题管理器实例
            is_first_run: 是否为首次运行
        """
        super().__init__()
        
        self.crypto_manager = crypto_manager
        self.storage_manager = storage_manager
        self.theme_manager = theme_manager
        self.is_first_run = is_first_run
        self.logger = get_logger()
        
        self.password_visible = False
        self.password_visible_confirm = False
        self.password_visible_answer = False
        
        self.init_ui()
        
        # 检查锁定状态
        self.check_lock_status()
    
    def init_ui(self):
        """
        初始化用户界面
        """
        self.setWindowTitle("安全密码管理器")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        # 标题
        title_label = QLabel("安全密码管理器")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel("保护您的所有密码")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle_label)
        
        main_layout.addSpacing(20)
        
        if self.is_first_run:
            self.init_create_password_ui(main_layout)
        else:
            self.init_login_ui(main_layout)
        
        self.setLayout(main_layout)
    
    def init_login_ui(self, layout):
        """
        初始化登录界面
        
        参数:
            layout: 主布局
        """
        # 登录表单组
        login_group = QGroupBox("登录")
        login_layout = QFormLayout()
        login_layout.setSpacing(15)
        
        # 密码输入
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("请输入主密码")
        self.password_input.returnPressed.connect(self.on_login)
        
        # 显示/隐藏密码按钮
        self.toggle_password_btn = QPushButton("显示")
        self.toggle_password_btn.setFixedWidth(60)
        self.toggle_password_btn.clicked.connect(self.toggle_password_visibility)
        
        password_layout = QHBoxLayout()
        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.toggle_password_btn)
        
        login_layout.addRow("主密码:", password_layout)
        
        # 错误提示
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: red;")
        login_layout.addRow("", self.error_label)
        
        login_group.setLayout(login_layout)
        layout.addWidget(login_group)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        # 忘记密码按钮
        forgot_btn = QPushButton("忘记密码")
        forgot_btn.clicked.connect(self.show_forgot_password)
        btn_layout.addWidget(forgot_btn)
        
        btn_layout.addStretch()
        
        # 登录按钮
        login_btn = QPushButton("登录")
        login_btn.setDefault(True)
        login_btn.clicked.connect(self.on_login)
        btn_layout.addWidget(login_btn)
        
        layout.addLayout(btn_layout)
        
        # 锁定提示标签
        self.lock_label = QLabel("")
        self.lock_label.setStyleSheet("color: red; font-weight: bold;")
        self.lock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lock_label.hide()
        layout.addWidget(self.lock_label)
        
        # 每秒更新锁定状态
        self.lock_timer = QTimer()
        self.lock_timer.timeout.connect(self.check_lock_status)
        self.lock_timer.start(1000)
    
    def init_create_password_ui(self, layout):
        """
        初始化创建主密码界面
        
        参数:
            layout: 主布局
        """
        # 创建密码表单组
        create_group = QGroupBox("创建主密码")
        create_layout = QFormLayout()
        create_layout.setSpacing(15)
        
        # 密码输入
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_input.setPlaceholderText("请输入主密码")
        self.new_password_input.textChanged.connect(self.on_password_changed)
        
        self.toggle_new_password_btn = QPushButton("显示")
        self.toggle_new_password_btn.setFixedWidth(60)
        self.toggle_new_password_btn.clicked.connect(self.toggle_new_password_visibility)
        
        new_password_layout = QHBoxLayout()
        new_password_layout.addWidget(self.new_password_input)
        new_password_layout.addWidget(self.toggle_new_password_btn)
        
        create_layout.addRow("主密码:", new_password_layout)
        
        # 密码强度提示
        self.strength_label = QLabel("")
        create_layout.addRow("密码强度:", self.strength_label)
        
        # 密码要求提示
        password_requirements = QLabel("要求：至少8位，包含字母、数字和特殊符号")
        password_requirements.setWordWrap(True)
        password_requirements.setStyleSheet("color: gray; font-size: 11px;")
        create_layout.addRow("", password_requirements)
        
        # 确认密码
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_input.setPlaceholderText("请再次输入主密码")
        
        self.toggle_confirm_password_btn = QPushButton("显示")
        self.toggle_confirm_password_btn.setFixedWidth(60)
        self.toggle_confirm_password_btn.clicked.connect(self.toggle_confirm_password_visibility)
        
        confirm_password_layout = QHBoxLayout()
        confirm_password_layout.addWidget(self.confirm_password_input)
        confirm_password_layout.addWidget(self.toggle_confirm_password_btn)
        
        create_layout.addRow("确认密码:", confirm_password_layout)
        
        # 安全问题
        self.security_question_combo = QComboBox()
        self.security_question_combo.addItems([
            "我出生的城市？",
            "我小学的名称？",
            "我母亲的名字？",
            "我父亲的名字？",
            "我的第一只宠物名字？",
            "自定义问题..."
        ])
        self.security_question_combo.currentTextChanged.connect(self.on_question_changed)
        
        create_layout.addRow("安全问题:", self.security_question_combo)
        
        # 自定义问题输入（初始隐藏）
        self.custom_question_input = QLineEdit()
        self.custom_question_input.setPlaceholderText("请输入自定义问题")
        self.custom_question_input.hide()
        create_layout.addRow("自定义问题:", self.custom_question_input)
        
        # 安全问题答案
        self.security_answer_input = QLineEdit()
        self.security_answer_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.security_answer_input.setPlaceholderText("请输入安全问题答案")
        
        self.toggle_answer_btn = QPushButton("显示")
        self.toggle_answer_btn.setFixedWidth(60)
        self.toggle_answer_btn.clicked.connect(self.toggle_answer_visibility)
        
        answer_layout = QHBoxLayout()
        answer_layout.addWidget(self.security_answer_input)
        answer_layout.addWidget(self.toggle_answer_btn)
        
        create_layout.addRow("答案:", answer_layout)
        
        create_group.setLayout(create_layout)
        layout.addWidget(create_group)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addStretch()
        
        # 创建按钮
        create_btn = QPushButton("创建")
        create_btn.setDefault(True)
        create_btn.clicked.connect(self.on_create_password)
        btn_layout.addWidget(create_btn)
        
        layout.addLayout(btn_layout)
    
    def toggle_password_visibility(self):
        """切换密码显示/隐藏"""
        self.password_visible = not self.password_visible
        if self.password_visible:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_password_btn.setText("隐藏")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_password_btn.setText("显示")
    
    def toggle_new_password_visibility(self):
        """切换新密码显示/隐藏"""
        self.password_visible = not self.password_visible
        if self.password_visible:
            self.new_password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_new_password_btn.setText("隐藏")
        else:
            self.new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_new_password_btn.setText("显示")
    
    def toggle_confirm_password_visibility(self):
        """切换确认密码显示/隐藏"""
        self.password_visible_confirm = not self.password_visible_confirm
        if self.password_visible_confirm:
            self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_confirm_password_btn.setText("隐藏")
        else:
            self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_confirm_password_btn.setText("显示")
    
    def toggle_answer_visibility(self):
        """切换答案显示/隐藏"""
        self.password_visible_answer = not self.password_visible_answer
        if self.password_visible_answer:
            self.security_answer_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_answer_btn.setText("隐藏")
        else:
            self.security_answer_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_answer_btn.setText("显示")
    
    def on_password_changed(self):
        """密码输入变化时更新强度提示"""
        password = self.new_password_input.text()
        if password:
            strength = validate_password_strength(password)
            level_text = {
                "weak": "弱",
                "medium": "中等",
                "strong": "强",
                "very_strong": "非常强"
            }
            level_color = {
                "weak": "red",
                "medium": "orange",
                "strong": "blue",
                "very_strong": "green"
            }
            self.strength_label.setText(level_text[strength["level"]])
            self.strength_label.setStyleSheet(f"color: {level_color[strength['level']]}; font-weight: bold;")
        else:
            self.strength_label.setText("")
    
    def on_question_changed(self, text):
        """安全问题选择变化"""
        if text == "自定义问题...":
            self.custom_question_input.show()
        else:
            self.custom_question_input.hide()
    
    def check_lock_status(self):
        """检查锁定状态"""
        lock_until = self.storage_manager.get_config("lock_until")
        
        # 只有在登录界面才检查锁定状态
        if not hasattr(self, 'lock_label'):
            return
        
        if lock_until and time.time() < lock_until:
            remaining = int(lock_until - time.time())
            minutes = remaining // 60
            seconds = remaining % 60
            
            self.lock_label.setText(f"账号已临时锁定，请等待 {minutes}分{seconds}秒")
            self.lock_label.show()
            
            if hasattr(self, 'password_input'):
                self.password_input.setEnabled(False)
            if hasattr(self, 'toggle_password_btn'):
                self.toggle_password_btn.setEnabled(False)
        else:
            self.lock_label.hide()
            
            if hasattr(self, 'password_input'):
                self.password_input.setEnabled(True)
            if hasattr(self, 'toggle_password_btn'):
                self.toggle_password_btn.setEnabled(True)
            
            # 清除锁定状态
            if lock_until:
                self.storage_manager.set_config("lock_until", None)
                self.storage_manager.set_config("failed_attempts", 0)
    
    def on_login(self):
        """登录按钮点击事件"""
        password = self.password_input.text().strip()
        
        if not password:
            self.error_label.setText("请输入主密码")
            return
        
        # 检查是否被锁定
        lock_until = self.storage_manager.get_config("lock_until")
        if lock_until and time.time() < lock_until:
            return
        
        # 加载加密数据
        encrypted_data = self.storage_manager.load_encrypted_data()
        
        if encrypted_data is None:
            self.error_label.setText("数据文件不存在或已损坏")
            return
        
        # 验证密码
        if self.crypto_manager.verify_password(encrypted_data, password):
            # 登录成功
            self.storage_manager.set_config("failed_attempts", 0)
            self.logger.info("登录成功")
            self.accept()
            self.login_success.emit()
        else:
            # 登录失败
            failed_attempts = self.storage_manager.get_config("failed_attempts", 0) + 1
            self.storage_manager.set_config("failed_attempts", failed_attempts)
            
            remaining = 5 - failed_attempts
            
            if remaining <= 0:
                # 锁定5分钟
                lock_until = time.time() + 5 * 60
                self.storage_manager.set_config("lock_until", lock_until)
                self.error_label.setText("密码错误次数过多，账号已临时锁定5分钟")
                self.check_lock_status()
            else:
                self.error_label.setText(f"密码错误，还剩 {remaining} 次机会")
            
            self.logger.warning(f"登录失败，尝试次数: {failed_attempts}")
    
    def on_create_password(self):
        """创建主密码按钮点击事件"""
        password = self.new_password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        
        # 验证密码
        valid, error_msg = validate_master_password(password)
        if not valid:
            QMessageBox.warning(self, "提示", error_msg)
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, "提示", "两次输入的密码不一致")
            return
        
        # 获取安全问题
        question = self.security_question_combo.currentText()
        if question == "自定义问题...":
            question = self.custom_question_input.text().strip()
            if not question:
                QMessageBox.warning(self, "提示", "请输入自定义安全问题")
                return
        
        answer = self.security_answer_input.text().strip()
        if not answer:
            QMessageBox.warning(self, "提示", "请输入安全问题答案")
            return
        
        # 哈希安全问题答案
        answer_hash, answer_salt = self.crypto_manager.hash_password_simple(answer)
        
        # 保存安全问题配置
        self.storage_manager.set_config("security_question", question)
        self.storage_manager.set_config("security_answer_hash", answer_hash)
        self.storage_manager.set_config("security_answer_salt", answer_salt)
        
        # 创建初始数据结构
        initial_data = {
            "passwords": [],
            "created_at": time.time()
        }
        
        # 加密并保存数据
        encrypted_data = self.crypto_manager.encrypt_data(initial_data, password)
        if self.storage_manager.save_encrypted_data(encrypted_data):
            QMessageBox.information(self, "成功", "主密码创建成功！")
            self.logger.info("主密码创建成功")
            self.accept()
            self.login_success.emit()
        else:
            QMessageBox.critical(self, "错误", "保存数据失败")
    
    def show_forgot_password(self):
        """显示忘记密码对话框"""
        dialog = ForgotPasswordDialog(
            self.crypto_manager,
            self.storage_manager,
            self
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # 密码重置成功
            QMessageBox.information(self, "成功", "密码已重置，请使用新密码登录")


class ForgotPasswordDialog(QDialog):
    """忘记密码对话框"""
    
    def __init__(self, crypto_manager, storage_manager, parent=None):
        super().__init__(parent)
        
        self.crypto_manager = crypto_manager
        self.storage_manager = storage_manager
        self.logger = get_logger()
        
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("忘记密码")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 获取安全问题
        question = self.storage_manager.get_config("security_question")
        
        if not question:
            layout.addWidget(QLabel("未设置安全问题，无法重置密码"))
            self.setLayout(layout)
            return
        
        # 显示安全问题
        question_label = QLabel(f"安全问题: {question}")
        question_label.setWordWrap(True)
        question_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(question_label)
        
        # 答案输入
        answer_layout = QFormLayout()
        self.answer_input = QLineEdit()
        self.answer_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.answer_input.setPlaceholderText("请输入安全问题答案")
        answer_layout.addRow("答案:", self.answer_input)
        layout.addLayout(answer_layout)
        
        # 新密码输入
        new_password_layout = QFormLayout()
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_input.setPlaceholderText("请输入新主密码")
        new_password_layout.addRow("新主密码:", self.new_password_input)
        layout.addLayout(new_password_layout)
        
        # 确认新密码
        confirm_password_layout = QFormLayout()
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_input.setPlaceholderText("请再次输入新主密码")
        confirm_password_layout.addRow("确认新密码:", self.confirm_password_input)
        layout.addLayout(confirm_password_layout)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        reset_btn = QPushButton("重置密码")
        reset_btn.clicked.connect(self.on_reset_password)
        btn_layout.addWidget(reset_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def on_reset_password(self):
        """重置密码"""
        answer = self.answer_input.text().strip()
        new_password = self.new_password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        
        # 验证答案
        answer_hash = self.storage_manager.get_config("security_answer_hash")
        answer_salt = self.storage_manager.get_config("security_answer_salt")
        
        if not self.crypto_manager.verify_hash(answer, answer_hash, answer_salt):
            QMessageBox.warning(self, "错误", "安全问题答案错误")
            return
        
        # 验证新密码
        valid, error_msg = validate_master_password(new_password)
        if not valid:
            QMessageBox.warning(self, "提示", error_msg)
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, "提示", "两次输入的密码不一致")
            return
        
        # 重新加密所有数据
        encrypted_data = self.storage_manager.load_encrypted_data()
        if encrypted_data is None:
            QMessageBox.critical(self, "错误", "无法加载数据")
            return
        
        # 尝试用旧密码解密（我们不知道旧密码，但我们知道答案正确）
        # 实际上，这个流程需要更复杂的处理，这里简化处理
        # 正确的做法应该是：用旧密码解密，然后用新密码重新加密
        # 但我们不知道旧密码，所以这实际上是不可行的
        # 这说明我们的安全设计需要改进
        
        QMessageBox.information(self, "提示", 
            "由于安全限制，无法通过安全问题直接重置密码。\n"
            "建议您删除数据文件重新创建，但这样会丢失所有密码数据。\n"
            "数据文件位置: " + self.storage_manager.get_data_file_path())
