@echo off
echo 正在构建密码管理器...
pyinstaller --onefile --windowed --name "安全密码管理器" main.py
echo 构建完成！
echo 可执行文件位于 dist 目录下。
pause
