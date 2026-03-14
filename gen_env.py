import os
import sys
from datetime import datetime
from pathlib import Path

def generate_env():
    if len(sys.argv) < 2:
        print("用法: python3 gen_env.py <BASE_LAB_NAME>")
        sys.exit(1)

    base_lab_name = sys.argv[1]
    
    # 1. 生成实验批次标识 (例如: MyLab_26.0221_1015)
    timestamp = datetime.now().strftime("%y.%m%d_%H%M")
    lab_with_time = f"{base_lab_name}_{timestamp}"

    # 2. 路径定义
    ENV_DIR = Path("/public/home/jwli/workSpace/yongkang26/26Feb-labs/tests/py_admin_single_cases_batch/envs")
    RESULT_DIR_PARENT = "/public/home/jwli/workSpace/yongkang26/26Feb-labs/tests"
    SUBMIT_SCRIPT = "/public/home/jwli/workSpace/yongkang26/26Feb-labs/benchamrk/submit_bench-single.sh"
    EXEC_BIN = "/public/home/jwli/workSpace/yongkang26/26Feb-labs/artifacts/ECAI2025_Cosy/Cosy/Cosy"
    
    # 确保配置文件夹存在
    ENV_DIR.mkdir(parents=True, exist_ok=True)
    
    env_file_path = ENV_DIR / f"{lab_with_time}.env"
    result_dir = f"{RESULT_DIR_PARENT}/{lab_with_time}"

    # 3. 写入内容
    content = f"""LAB_NAME="{lab_with_time}"
RESULT_DIR_PARENT="{RESULT_DIR_PARENT}"
RESULT_DIR="{result_dir}"
SUBMIT_SCRIPT="{SUBMIT_SCRIPT}"
EXEC_BIN="{EXEC_BIN}"
"""
    
    with open(env_file_path, "w") as f:
        f.write(content)
    
    print(f"✅ 实验批次 [{lab_with_time}] 已创建")
    print(f"📄 配置文件: {env_file_path}")
    print(f"📂 结果目录: {result_dir}")
    print(f"\n后续提交请使用: python3 submit_job.py {lab_with_time} <CASE_PATH>")

if __name__ == "__main__":
    generate_env()
