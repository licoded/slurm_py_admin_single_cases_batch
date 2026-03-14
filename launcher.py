import subprocess
import sys
import os
import re
from pathlib import Path

# --- 路径配置 ---
PYTHON_BIN = "/public/home/jwli/python3/bin/python3"
BASE_DIR = Path("/public/home/jwli/workSpace/yongkang26/26Feb-labs/tests/py_admin_single_cases_batch")

GEN_ENV_SCRIPT = BASE_DIR / "gen_env.py"
FEEDER_SCRIPT = BASE_DIR / "smart_feeder.py"
LOG_DIR = BASE_DIR / "feeder_logs"

def run_launcher(base_name):
    # --- 第一阶段：调用 gen_env.py ---
    print(f"🛠️  正在执行环境生成脚本...")
    
    gen_cmd = [PYTHON_BIN, str(GEN_ENV_SCRIPT), base_name]
    gen_result = subprocess.run(gen_cmd, capture_output=True, text=True)
    
    # 无论成功与否，先打印原脚本的输出，方便用户看到 ✅ 符号
    print(gen_result.stdout)
    
    if gen_result.returncode != 0:
        print(f"❌ gen_env.py 执行失败:\n{gen_result.stderr}")
        return

    # --- 增强版正则提取 ---
    # 匹配模式：实验批次 [内容] 已创建
    # 使用 Named Group (?P<name>...) 让代码可读性更高
    id_pattern = r"实验批次 \[(?P<lab_id>.*?)\] 已创建"
    match = re.search(id_pattern, gen_result.stdout)
    
    if not match:
        print("❌ 无法解析实验 ID。请检查 gen_env.py 的输出格式是否发生变化。")
        return
    
    lab_id = match.group("lab_id")
    print(f"✨ 识别到实验 ID: {lab_id}")

    # --- 第二阶段：启动调度器并模拟 tee ---
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / f"{lab_id}.log"

    feeder_cmd = [PYTHON_BIN, "-u", str(FEEDER_SCRIPT), lab_id]

    print(f"🚀 启动调度器... \n📝 日志: {log_file}\n" + "="*60)

    with open(log_file, "w") as f:
        process = subprocess.Popen(
            feeder_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        for line in process.stdout:
            sys.stdout.write(line)
            f.write(line)
            sys.stdout.flush()
            f.flush()

    return_code = process.wait()
    print("="*60)
    if return_code == 0:
        print(f"🎉 实验 {lab_id} 提交流程结束。")
    else:
        print(f"⚠️ 调度器退出异常，状态码: {return_code}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 launcher.py <BASE_LAB_NAME>")
        sys.exit(1)
    
    run_launcher(sys.argv[1])
