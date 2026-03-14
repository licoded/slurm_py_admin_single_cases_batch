import subprocess
import time
import random
import sys
import os
from pathlib import Path

# --- 配置区 ---
# 你的任务列表路径
LIST_FILE = "/public/home/jwli/workSpace/yongkang26/26Feb-labs/benchamrk/ltlf_file_list.txt"
# 刚才你测试成功的提交脚本路径
SUBMIT_SCRIPT_PY = "/public/home/jwli/workSpace/yongkang26/26Feb-labs/tests/py_admin_single_cases_batch/submit_job.py"
# 你的 Python 解释器路径
PYTHON_BIN = "/public/home/jwli/python3/bin/python3"

MAX_LIMIT = 290        # 任务总数红线 (squeue -u $USER | wc -l)
BASE_SLEEP = 5         # 初始检查间隔 (5秒)
MAX_SLEEP = 80         # 最大退避间隔 (80秒)
# --------------

def get_active_jobs():
    """获取当前用户在队列中的任务总数"""
    try:
        cmd = "squeue -u $USER -h | wc -l"
        res = subprocess.check_output(cmd, shell=True).decode().strip()
        return int(res)
    except Exception:
        return MAX_LIMIT # 出错时保守处理

def run_feeder(lab_id):
    # 1. 检查任务列表
    if not os.path.exists(LIST_FILE):
        print(f"❌ 错误: 找不到任务列表文件 {LIST_FILE}", flush=True)
        return

    with open(LIST_FILE, 'r') as f:
        all_cases = [line.strip() for line in f if line.strip()]
    
    total_cases = len(all_cases)
    random.shuffle(all_cases) # 随机打乱任务
    
    print(f"✅ 已加载 {total_cases} 个任务，实验 ID: {lab_id}", flush=True)
    print(f"🚀 调度启动，目标上限: {MAX_LIMIT}", flush=True)

    submitted_count = 0
    current_sleep = BASE_SLEEP

    while submitted_count < total_cases:
        current_jobs = get_active_jobs()
        can_submit = MAX_LIMIT - current_jobs

        if can_submit > 0:
            # 有空位，提交任务
            num_to_submit = min(can_submit, total_cases - submitted_count)
            
            for _ in range(num_to_submit):
                case_path = all_cases[submitted_count]
                
                # 直接调用你现有的 submit_job.py
                # 这样做最省事，因为它已经处理好了日志路径、.env 读取和 job_name 生成
                subprocess.run([PYTHON_BIN, "-u", SUBMIT_SCRIPT_PY, lab_id, case_path])
                
                submitted_count += 1
            
            print(f" \n>>> [{time.strftime('%H:%M:%S')}] 批量提交完成。当前进度: {submitted_count}/{total_cases}", flush=True)
            current_sleep = BASE_SLEEP # 重置避让时间
        else:
            # 队列满了，执行指数避让
            print(f"⚠️ [{time.strftime('%H:%M:%S')}] 队列已满 ({current_jobs})，{current_sleep}s 后重试...", flush=True)
            time.sleep(current_sleep)
            current_sleep = min(current_sleep * 2, MAX_SLEEP)
            continue # 跳过下面的 sleep，直接进入下一轮逻辑

        time.sleep(current_sleep)

    print(f"🎉 所有任务 ({total_cases}) 已全部提交完毕！", flush=True)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 smart_feeder.py <LAB_ID>", flush=True)
        sys.exit(1)
    
    run_feeder(sys.argv[1])
