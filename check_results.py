import os
import sys
import glob
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path

# --- 默认配置 ---
FILE_EXT = "**/*.res"
CHUNK_SIZE = 4096  # 每次读取末尾 4KB

def get_status(file_path):
    """高效扫描文件末尾关键词"""
    try:
        with open(file_path, 'rb') as f:
            f.seek(0, os.SEEK_END)
            filesize = f.tell()
            if filesize == 0: return 'Empty'
            
            read_size = min(filesize, CHUNK_SIZE)
            f.seek(-read_size, os.SEEK_END)
            chunk = f.read().decode('utf-8', errors='ignore')
            
            # 逻辑匹配
            if 'Unrealizable' in chunk:
                return 'Unrealizable'
            elif 'Realizable' in chunk:
                return 'Realizable'
    except Exception:
        pass
    return 'Failed/Other'

def main():
    # 1. 参数解析
    if len(sys.argv) < 2:
        print("用法: python3 check_results.py <LAB_DIRECTORY_PATH>")
        print("示例: python3 check_results.py ./test-sgb-002_26.0221_0940")
        sys.exit(1)

    # 自动转换路径（处理相对和绝对路径）
    target_dir = Path(sys.argv[1]).resolve()
    
    if not target_dir.is_dir():
        print(f"❌ 错误: 路径不存在或不是目录: {target_dir}")
        sys.exit(1)

    # 2. 构造搜索通配符
    search_pattern = str(target_dir / FILE_EXT)
    
    print(f"🔍 正在递归扫描: {target_dir}", flush=True)
    files = glob.glob(search_pattern, recursive=True)
    total_files = len(files)
    
    if total_files == 0:
        print("Empty: 未找到任何 .res 文件。")
        return

    print(f"📂 找到 {total_files} 个文件。正在并行分析 (使用所有 CPU 核心)...", flush=True)

    # 3. 并行计算
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(get_status, files))

    # 4. 统计与展示
    counts = Counter(results)
    
    print("\n" + "="*40)
    print(f"{'实验目录:':<12} {target_dir.name}")
    print("-" * 40)
    print(f"{'Status':<18} | {'Count':<10}")
    print("-" * 40)
    
    # 按数量降序排列输出
    for status, count in counts.most_common():
        print(f"{status:<18} | {count:<10}")
        
    print("=" * 40)
    print(f"总计完成度: {sum(counts.values())}/{total_files} (含空文件/失败)")

if __name__ == "__main__":
    main()
