@echo off
echo OceanBase AI Workshop - 数据库连接测试
echo ================================================
echo.

REM 检查 Python 是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未找到，请确保 Python 已安装并添加到 PATH
    pause
    exit /b 1
)

REM 使用 Poetry 运行测试脚本
echo 使用 Poetry 运行数据库连接测试...
poetry run python test_db_connection.py

echo.
echo 测试完成，按任意键退出...
pause >nul
