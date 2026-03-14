import os
import sys
import subprocess
import re
from pathlib import Path

def get_case_name(case_path):
    path = Path(case_path)
    filename = path.stem
    path_str = str(path)

    # 路径解析逻辑
    if "Single-Counter" in path_str:
        return f"Single_{filename.replace('counter_', '')}"
    if "Double-Counter" in path_str:
        return f"Double_{filename.replace('counters_', '')}"
    
    match_tree = re.search(r'tree_size_(\d+)', path_str)
    if match_tree:
        return f"t{match_tree.group(1)}_{filename}"

    match_lydia = re.search(r'case_(\d+)', path_str)
    if "Lydia" in path_str and match_lydia:
        return f"case_{match_lydia.group(1)}_{filename}"

    if "Syft" in path_str:
        return f"{path.parent.name}_{filename}"

    return filename

def submit():
    if len(sys.argv) < 3:
        print("用法: python3 submit_job.py <LAB_ID> <CASE_PATH>")
        sys.exit(1)

    lab_id = sys.argv[1]
    case_path = sys.argv[2]
    
    # 1. 动态拼接并读取对应的 .env 文件
    env_file = Path(f"/public/home/jwli/workSpace/yongkang26/26Feb-labs/tests/py_admin_single_cases_batch/envs/{lab_id}.env")
    
    if not env_file.exists():
        print(f"错误: 找不到配置文件 {env_file}")
        sys.exit(1)

    configs = {}
    with open(env_file, "r") as f:
        for line in f:
            if '=' in line:
                k, v = line.strip().split('=', 1)
                configs[k] = v.strip('"').strip("'")

    # 2. 解析任务名称
    case_name = get_case_name(case_path)
    job_full_name = f"{configs['LAB_NAME']}-{case_name}"

    # 3. 提交 Slurm
    log_dir=Path(configs['RESULT_DIR_PARENT']) / "log" / configs['LAB_NAME'] / Path(case_path).parent
    os.makedirs(log_dir, exist_ok=True)
    log_path=log_dir / Path(case_path).stem
    cmd = [
        "sbatch",
        f"--output={log_path}.out",
        f"--error={log_path}.err",
        f"--job-name={job_full_name}",
        configs['SUBMIT_SCRIPT'],
        configs['EXEC_BIN'],
        configs['RESULT_DIR'],
        case_path
    ]

    print(f"🚀 [{lab_id}] 正在提交: {case_name} ... ", end="", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        print(f"成功 (Job ID: {res.stdout.strip().split()[-1]})")
    else:
        print(f"失败!\n{res.stderr}")

if __name__ == "__main__":
    submit()
