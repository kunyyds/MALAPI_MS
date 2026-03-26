#!/usr/bin/python3
import argparse
import sys
import time
import logging
from pathlib import Path
from binaryninja import load, filemetadata

# 配置日志输出格式
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)


def _main():
    # ======================
    # 解析命令行参数
    # ======================
    parser = argparse.ArgumentParser(
        description="将 PE 文件转换为 BNDB 数据库文件（使用 Binary Ninja）"
    )
    parser.add_argument("--exe", help="PE 文件路径", required=True)
    parser.add_argument("--output", help="输出 BNDB 文件路径", required=True)
    args = parser.parse_args()

    fn = Path(args.exe)  # 输入的 PE 文件
    output = Path(args.output)  # 输出的 BNDB 文件

    # ======================
    # 检查输入文件是否存在
    # ======================
    if not fn.exists():
        logging.error(f"{fn} 文件不存在.")
        sys.exit(1)

    # ======================
    # 检查输出文件是否已存在
    # ======================
    if output.exists():
        logging.error(f"{output} 已存在，不会覆盖.")
        sys.exit(1)

    # ======================
    # 使用 Binary Ninja 进行分析
    # ======================
    try:
        start = time.time()
        bv = load(str(fn), update_analysis=False)  # 加载文件，但不立即分析
        bv.update_analysis_and_wait()  # 执行完整分析并等待完成
        logging.info(
            f"Binary Ninja 完成分析: {fn} (耗时 {time.time() - start:.2f} 秒)."
        )
    except Exception as e:
        logging.exception(f"加载 {fn} 失败: {e}")
        sys.exit(1)

    # ======================
    # 确保输出文件夹存在
    # ======================
    output.parent.mkdir(parents=True, exist_ok=True)

    # ======================
    # 保存 BNDB 数据库文件
    # ======================
    start = time.time()
    bv.create_database(str(output), None, filemetadata.SaveSettings())
    logging.info(f"BNDB 文件已生成: {output} (耗时 {time.time() - start:.2f} 秒).")


if __name__ == "__main__":
    _main()
