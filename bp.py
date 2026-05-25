#!/usr/bin/env python3
import sys
import json
import os
from datetime import datetime, timedelta
from statistics import mean

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bp_data.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cmd_add(systolic, diastolic):
    try:
        systolic = int(systolic)
        diastolic = int(diastolic)
    except ValueError:
        print("错误：收缩压和舒张压必须是整数")
        sys.exit(1)

    if not (60 <= systolic <= 300) or not (40 <= diastolic <= 200):
        print("输入数值异常，收缩压应在60-300之间，舒张压应在40-200之间")
        return

    record = {
        "systolic": systolic,
        "diastolic": diastolic,
        "timestamp": datetime.now().isoformat()
    }

    data = load_data()
    data.append(record)
    save_data(data)

    dt = datetime.fromisoformat(record["timestamp"])
    print(f"已记录: {dt.strftime('%Y-%m-%d %H:%M')}  收缩压 {systolic} mmHg / 舒张压 {diastolic} mmHg")
    print(f"共 {len(data)} 条记录")


def classify_bp(systolic, diastolic):
    if systolic >= 160 or diastolic >= 100:
        return "高血压二级"
    elif systolic >= 140 or diastolic >= 90:
        return "高血压一级"
    elif systolic >= 120 or diastolic >= 80:
        return "偏高"
    else:
        return "正常"


def cmd_log():
    data = load_data()
    if not data:
        print("暂无记录")
        return

    recent = data[-14:]
    print(f"最近 {len(recent)} 条记录 (共 {len(data)} 条):")
    print("-" * 55)
    print(f"{'日期时间':<18}  {'收缩压':>6}  {'舒张压':>6}  {'状态'}")
    print("-" * 55)

    for record in recent:
        dt = datetime.fromisoformat(record["timestamp"])
        status = classify_bp(record["systolic"], record["diastolic"])
        print(f"{dt.strftime('%Y-%m-%d %H:%M'):<18}  {record['systolic']:>6}  {record['diastolic']:>6}  {status}")


def cmd_stats():
    data = load_data()
    if not data:
        print("暂无记录")
        return

    cutoff = datetime.now() - timedelta(days=30)
    recent = [
        r for r in data
        if datetime.fromisoformat(r["timestamp"]) >= cutoff
    ]

    if not recent:
        print("最近30天暂无记录")
        return

    systolic_values = [r["systolic"] for r in recent]
    diastolic_values = [r["diastolic"] for r in recent]

    print(f"最近30天统计 (共 {len(recent)} 条记录):")
    print("-" * 45)
    print(f"{'':<12}  {'收缩压':>8}  {'舒张压':>8}")
    print(f"{'平均值':<12}  {mean(systolic_values):>8.1f}  {mean(diastolic_values):>8.1f}")
    print(f"{'最高值':<12}  {max(systolic_values):>8}  {max(diastolic_values):>8}")
    print(f"{'最低值':<12}  {min(systolic_values):>8}  {min(diastolic_values):>8}")


def cmd_risk():
    data = load_data()
    if not data:
        print("暂无记录，无法评估")
        return

    n = min(5, len(data))
    recent = data[-n:]

    avg_systolic = mean(r["systolic"] for r in recent)
    avg_diastolic = mean(r["diastolic"] for r in recent)

    risk_level = classify_bp(avg_systolic, avg_diastolic)

    print(f"基于最近{n}次平均：收缩压{avg_systolic:.1f}/舒张压{avg_diastolic:.1f} - {risk_level}")


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python bp.py add <收缩压> <舒张压>  - 添加血压记录")
        print("  python bp.py log                     - 查看最近14次记录")
        print("  python bp.py stats                   - 最近30天统计")
        print("  python bp.py risk                    - 风险评估")
        sys.exit(1)

    command = sys.argv[1]

    if command == "add":
        if len(sys.argv) != 4:
            print("用法: python bp.py add <收缩压> <舒张压>")
            sys.exit(1)
        cmd_add(sys.argv[2], sys.argv[3])
    elif command == "log":
        cmd_log()
    elif command == "stats":
        cmd_stats()
    elif command == "risk":
        cmd_risk()
    else:
        print(f"未知命令: {command}")
        print("可用命令: add, log, stats, risk")
        sys.exit(1)


if __name__ == "__main__":
    main()
