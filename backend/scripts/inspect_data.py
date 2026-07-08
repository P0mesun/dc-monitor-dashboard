from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_FILES = ["host_detail.dat", "mod_detail.dat", "pref_tsar.dat", "disk_tsar.dat"]


def read_sample(path: Path, nrows: int = 5) -> pd.DataFrame:
    for encoding in ("utf-8", "gbk", "gb18030"):
        try:
            return pd.read_csv(path, sep="\t", encoding=encoding, nrows=nrows)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path, sep="\t", nrows=nrows)


def count_rows(path: Path) -> int:
    with path.open("rb") as f:
        return max(sum(1 for _ in f) - 1, 0)


def main() -> None:
    print("数据中心运行监控数据文件概览")
    print("=" * 80)
    for name in DATA_FILES:
        path = ROOT / name
        if not path.exists():
            print(f"未找到: {name}")
            continue
        df = read_sample(path)
        print(f"\n文件: {name}")
        print(f"路径: {path}")
        print(f"格式: 制表符分隔 DAT/TXT")
        print(f"估计行数: {count_rows(path)}")
        print(f"字段: {', '.join(df.columns)}")
        if "ts" in df.columns:
            print("时间字段: ts，毫秒级 Unix 时间戳")
        if "hostid" in df.columns:
            print("主机字段: hostid")
        if "mod" in df.columns:
            print("指标字段: mod")
        print("样例:")
        print(df.to_string(index=False))

    print("\n指标建议:")
    print("- pref_tsar: CPU、内存、网络、负载、进程运行指标")
    print("- disk_tsar: 磁盘吞吐、利用率、I/O 等待、服务时间")
    print("- host_detail: 主机、负责人、型号、机房、机柜维度")
    print("- mod_detail: 指标中文说明、单位、类型、标签维度")


if __name__ == "__main__":
    main()
