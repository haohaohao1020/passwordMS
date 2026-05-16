#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加密模块
提供 AES-256-CBC 加密解密功能，使用 PBKDF2 密钥派生
"""

import os
import json
import base64
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes
from Crypto.Hash import SHA256
from utils.logger import get_logger


class CryptoManager:
    """
    加密管理器类
    提供数据的加密解密功能
    """
    
    def __init__(self):
        """
        初始化加密管理器
        """
        self.logger = get_logger()
        self.key = None
        self.salt = None
        self.iterations = 100000  # PBKDF2 迭代次数
        
    def generate_salt(self, length=16):
        """
        生成随机盐值
        
        参数:
            length (int): 盐值长度
            
        返回:
            bytes: 随机盐值
        """
        return get_random_bytes(length)
    
    def derive_key(self, password, salt, iterations=None):
        """
        使用 PBKDF2 派生密钥
        
        参数:
            password (str): 主密码
            salt (bytes): 盐值
            iterations (int): 迭代次数，None则使用默认值
            
        返回:
            bytes: 派生的密钥 (32字节，AES-256)
        """
        if iterations is None:
            iterations = self.iterations
            
        # 使用 PBKDF2 派生密钥
        key = PBKDF2(
            password,
            salt,
            dkLen=32,  # AES-256 需要 256位密钥
            count=iterations,
            hmac_hash_module=SHA256
        )
        return key
    
    def encrypt_data(self, data, password):
        """
        加密数据
        
        参数:
            data (dict): 要加密的数据（字典格式）
            password (str): 主密码
            
        返回:
            dict: 加密后的数据，包含 ciphertext, salt, iv, iterations
        """
        try:
            # 将数据转换为 JSON 字符串
            plaintext = json.dumps(data, ensure_ascii=False).encode('utf-8')
            
            # 生成盐值和 IV
            salt = self.generate_salt(16)
            iv = get_random_bytes(16)  # AES-CBC IV 固定 16字节
            
            # 派生密钥
            key = self.derive_key(password, salt)
            
            # 填充 PKCS7
            padding_length = AES.block_size - (len(plaintext) % AES.block_size)
            plaintext += bytes([padding_length]) * padding_length
            
            # 加密
            cipher = AES.new(key, AES.MODE_CBC, iv)
            ciphertext = cipher.encrypt(plaintext)
            
            # 返回加密数据
            return {
                'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
                'salt': base64.b64encode(salt).decode('utf-8'),
                'iv': base64.b64encode(iv).decode('utf-8'),
                'iterations': self.iterations
            }
            
        except Exception as e:
            self.logger.error(f"加密失败: {str(e)}", exc_info=True)
            raise
    
    def decrypt_data(self, encrypted_data, password):
        """
        解密数据
        
        参数:
            encrypted_data (dict): 加密数据
            password (str): 主密码
            
        返回:
            dict: 解密后的数据
        """
        try:
            # 解码 base64
            ciphertext = base64.b64decode(encrypted_data['ciphertext'])
            salt = base64.b64decode(encrypted_data['salt'])
            iv = base64.b64decode(encrypted_data['iv'])
            iterations = encrypted_data.get('iterations', self.iterations)
            
            # 派生密钥
            key = self.derive_key(password, salt, iterations)
            
            # 解密
            cipher = AES.new(key, AES.MODE_CBC, iv)
            plaintext = cipher.decrypt(ciphertext)
            
            # 移除 PKCS7 填充
            padding_length = plaintext[-1]
            plaintext = plaintext[:-padding_length]
            
            # 解析 JSON
            data = json.loads(plaintext.decode('utf-8'))
            
            return data
            
        except Exception as e:
            self.logger.error(f"解密失败: {str(e)}")
            raise ValueError("密码错误或数据已损坏")
    
    def verify_password(self, encrypted_data, password):
        """
        验证密码是否正确
        
        参数:
            encrypted_data (dict): 加密数据
            password (str): 要验证的密码
            
        返回:
            bool: 密码是否正确
        """
        try:
            self.decrypt_data(encrypted_data, password)
            return True
        except (ValueError, Exception):
            return False
    
    def hash_password_simple(self, password, salt=None):
        """
        简单的密码哈希（用于安全问题答案等）
        
        参数:
            password (str): 要哈希的密码
            salt (bytes): 盐值，None则自动生成
            
        返回:
            tuple: (hash_hex, salt_hex)
        """
        if salt is None:
            salt = self.generate_salt(16)
        
        # 使用 SHA256 进行简单哈希
        h = SHA256.new()
        h.update(salt + password.encode('utf-8'))
        
        return h.hexdigest(), salt.hex()
    
    def verify_hash(self, password, hash_hex, salt_hex):
        """
        验证哈希值
        
        参数:
            password (str): 要验证的密码
            hash_hex (str): 存储的哈希值
            salt_hex (str): 存储的盐值
            
        返回:
            bool: 是否匹配
        """
        try:
            salt = bytes.fromhex(salt_hex)
            h = SHA256.new()
            h.update(salt + password.encode('utf-8'))
            return h.hexdigest() == hash_hex
        except Exception as e:
            self.logger.error(f"哈希验证失败: {str(e)}")
            return False
