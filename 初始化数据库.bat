@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo   数据库初始化工具
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] 检查Python环境...
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误：未找到Python，请确保已安装Python 3.8+
    pause
    exit /b 1
)
python --version

echo.
echo [2/4] 激活虚拟环境...
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
    echo ✅ 虚拟环境已激活
) else (
    echo ⚠️ 未找到虚拟环境，使用系统Python
)

echo.
echo [3/4] 检查依赖包...
python -c "import sqlalchemy" >nul 2>&1
if %errorlevel% neq 0 (
    echo ⏳ 正在安装依赖包...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ 安装依赖失败！
        pause
        exit /b 1
    )
) else (
    echo ✅ 依赖包已就绪
)

echo.
echo [4/4] 执行数据库初始化...
echo ----------------------------------------
python init_db.py

if %errorlevel% equ 0 (
    echo.
    echo ----------------------------------------
    echo ✅ 数据库初始化成功完成！
    echo.
    echo 📊 初始化数据：
    echo   - 预算总额：¥1,000,000.00
    echo   - 业务事件：5条（总金额¥190,000）
    echo   - 财务凭证：5条
    echo.
    echo 💡 现在可以运行以下命令启动应用：
    echo   streamlit run app.py
    echo ----------------------------------------
) else (
    echo.
    echo ❌ 数据库初始化失败！
    echo 请检查上方错误信息
)

echo.
pause
