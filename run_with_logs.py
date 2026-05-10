import subprocess
import sys
import time

print("启动 Streamlit 应用...")
print("=" * 50)

# 启动 Streamlit
process = subprocess.Popen(
    [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8501"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd="c:\\Users\\29838\\Desktop\\制造业业财联动的实时预算控制装置"
)

# 读取输出
start_time = time.time()
while time.time() - start_time < 15:  # 等待最多15秒
    line = process.stdout.readline()
    if line:
        print(line.strip())
        if "Error" in line or "error" in line or "Exception" in line or "Traceback" in line:
            print("\n" + "=" * 50)
            print("检测到错误，继续读取更多信息...")
            # 继续读取更多错误信息
            for _ in range(20):
                line = process.stdout.readline()
                if line:
                    print(line.strip())
                else:
                    break
            break
    time.sleep(0.5)

process.terminate()
