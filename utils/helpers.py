#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
辅助工具模块
提供通用的辅助函数
"""

import re
import string
import random
from datetime import datetime


def validate_password_strength(password):
    """
    验证密码强度
    
    参数:
        password (str): 要检测的密码
        
    返回:
        dict: 包含强度信息的字典
            - level: 强度等级 (weak, medium, strong, very_strong)
            - score: 分数 (0-100)
            - issues: 问题列表
    """
    score = 0
    issues = []
    
    # 检查长度
    length = len(password)
    if length < 6:
        issues.append("密码长度太短")
        score -= 20
    elif length >= 8:
        score += 20
    if length >= 12:
        score += 15
    if length >= 16:
        score += 15
    
    # 检查字符类型
    has_lower = bool(re.search(r'[a-z]', password))
    has_upper = bool(re.search(r'[A-Z]', password))
    has_digit = bool(re.search(r'\d', password))
    has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
    
    char_types = sum([has_lower, has_upper, has_digit, has_special])
    
    if char_types == 1:
        issues.append("密码字符类型单一")
        score -= 10
    else:
        score += char_types * 15
    
    # 检查是否为常见弱密码
    weak_passwords = [
        "123456", "password", "12345678", "qwerty",
        "123456789", "12345", "1234", "111111",
        "123123", "abc123", "password1", "000000"
    ]
    
    if password.lower() in weak_passwords:
        issues.append("这是常见的弱密码")
        score -= 30
    
    # 检查连续字符
    if re.search(r'(.)\1{2,}', password):
        issues.append("包含连续重复字符")
        score -= 10
    
    # 检查顺序字符
    sequences = ["abcdefghijklmnopqrstuvwxyz", "0123456789"]
    for seq in sequences:
        for i in range(len(seq) - 3):
            if seq[i:i+3] in password.lower():
                issues.append("包含顺序字符")
                score -= 5
                break
    
    # 确保分数在 0-100 范围内
    score = max(0, min(100, score))
    
    # 判断强度等级
    if score < 30:
        level = "weak"
    elif score < 50:
        level = "medium"
    elif score < 75:
        level = "strong"
    else:
        level = "very_strong"
    
    return {
        "level": level,
        "score": score,
        "issues": issues
    }


def generate_password(length=16, use_upper=True, use_lower=True, 
                   use_digits=True, use_special=True):
    """
    生成随机密码
    
    参数:
        length (int): 密码长度
        use_upper (bool): 是否包含大写字母
        use_lower (bool): 是否包含小写字母
        use_digits (bool): 是否包含数字
        use_special (bool): 是否包含特殊符号
        
    返回:
        str: 生成的密码
    """
    chars = ""
    
    if use_upper:
        chars += string.ascii_uppercase
    if use_lower:
        chars += string.ascii_lowercase
    if use_digits:
        chars += string.digits
    if use_special:
        chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    if not chars:
        chars = string.ascii_letters
    
    # 使用加密安全的随机数生成
    rng = random.SystemRandom()
    
    password = ''.join(rng.choice(chars) for _ in range(length))
    
    return password


def get_current_timestamp():
    """
    获取当前时间戳
    
    返回:
        str: 格式化的时间字符串
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def validate_master_password(password):
    """
    验证主密码是否符合要求
    
    参数:
        password (str): 主密码
        
    返回:
        tuple: (是否有效, 错误信息)
    """
    if len(password) < 8:
        return False, "密码长度必须至少8位"
    
    has_letter = bool(re.search(r'[a-zA-Z]', password))
    has_digit = bool(re.search(r'\d', password))
    has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
    
    if not (has_letter and has_digit and has_special):
        return False, "密码必须包含字母、数字和特殊符号"
    
    return True, ""


def format_bytes_highlight(text, keyword):
    """
    高亮文本中的关键词
    
    参数:
        text (str): 原始文本
        keyword (str): 要高亮的关键词
        
    返回:
        str: 带HTML高亮的文本
    """
    if not keyword:
        return text
    
    # 简单的高亮处理，不区分大小写
    pattern = re.compile(re.escape(keyword), re.IGNORECASE)
    return pattern.sub(lambda m: f'<span style="background-color: yellow; color: black;">{m.group()}</span>', text)
