import subprocess
import time

while True:
    print(f"Starting CSX.py at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    try:
        result = subprocess.run(["python", "CSX.py"])
        if result.returncode == 0:
            print("CSX.py finished normally.")
            # 如果 CSX.py 自己判断都做完就退出了
            break
    except Exception as e:
        print("Error:", e)
    print(f"CSX.py crashed or exited at {time.strftime('%Y-%m-%d %H:%M:%S')}, restarting in 5 sec...")
    time.sleep(5)
