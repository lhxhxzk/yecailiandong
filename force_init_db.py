import os
import sys
import shutil
import subprocess

print("=" * 60)
print("🔄 强制重新初始化数据库")
print("=" * 60)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "budget_control.db")

# 步骤1：停止Streamlit进程
print("\n[1/4] 停止所有相关进程...")
try:
    if os.name == 'nt':  # Windows
        subprocess.run(['taskkill', '/F', '/IM', 'streamlit.exe'],
                      capture_output=True, timeout=5)
        print("   ✅ 已尝试停止 Streamlit 进程")
except Exception as e:
    print(f"   ⚠️ 停止进程时出错: {e}")

# 步骤2：强制删除数据库文件
print(f"\n[2/4] 删除旧数据库: {DB_FILE}")
if os.path.exists(DB_FILE):
    try:
        os.remove(DB_FILE)
        print("   ✅ 数据库文件已删除")
    except PermissionError:
        print("   ⚠️ 文件被占用，尝试强制删除...")
        try:
            if os.name == 'nt':
                subprocess.run(['cmd', '/c', f'del /F /Q "{DB_FILE}"'],
                             capture_output=True, timeout=5)
                if not os.path.exists(DB_FILE):
                    print("   ✅ 强制删除成功")
                else:
                    print("   ❌ 无法删除，请手动关闭占用程序")
                    input("按回车键退出...")
                    sys.exit(1)
        except Exception as e2:
            print(f"   ❌ 强制删除失败: {e2}")
            sys.exit(1)
else:
    print("   ℹ️  数据库文件不存在")

# 步骤3：重新初始化数据库
print("\n[3/4] 执行数据库初始化...")
try:
    result = subprocess.run(
        [sys.executable, 'init_db.py'],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        timeout=30
    )
    
    if result.returncode == 0:
        print("   ✅ 初始化成功！")
        print("\n   输出信息:")
        for line in result.stdout.strip().split('\n'):
            print(f"      {line}")
    else:
        print("   ❌ 初始化失败！")
        print(f"\n   错误信息:")
        for line in result.stderr.strip().split('\n'):
            print(f"      {line}")
        sys.exit(1)
        
except subprocess.TimeoutExpired:
    print("   ❌ 初始化超时（>30秒）")
    sys.exit(1)
except Exception as e:
    print(f"   ❌ 执行出错: {e}")
    sys.exit(1)

# 步骤4：验证结果
print("\n[4/4] 验证初始化结果...")
if os.path.exists(DB_FILE):
    file_size = os.path.getsize(DB_FILE)
    print(f"   ✅ 数据库文件已创建: {file_size:,} 字节 ({file_size/1024:.1f} KB)")
    
    import sqlite3
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    budget_count = cursor.execute('SELECT COUNT(*) FROM budgets').fetchone()[0]
    event_count = cursor.execute('SELECT COUNT(*) FROM business_events').fetchone()[0]
    voucher_count = cursor.execute('SELECT COUNT(*) FROM financial_vouchers').fetchone()[0]
    
    conn.close()
    
    print(f"   📊 预算记录: {budget_count} 条")
    print(f"   📋 业务事件: {event_count} 条")
    print(f"   🧾 财务凭证: {voucher_count} 条")
else:
    print("   ❌ 数据库文件未创建")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ 数据库强制重新初始化完成！")
print("=" * 60)
print("\n💡 现在可以运行以下命令启动应用:")
print("   streamlit run app.py")
print("\n🌐 访问地址: http://localhost:8501")
print("=" * 60)

input("\n按回车键退出...")
