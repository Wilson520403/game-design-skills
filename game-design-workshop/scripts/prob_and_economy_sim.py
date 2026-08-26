#!/usr/bin/env python3
"""
Game Design Workshop: Probability & Virtual Economy Simulator
纸面原型蒙特卡洛掷骰期望模拟器与虚拟经济水龙头/沉没口多回合推演工具。

Usage:
    python prob_and_economy_sim.py --dice "3d6"
    python prob_and_economy_sim.py --dice "2d6+2 vs 1d12" --trials 20000
    python prob_and_economy_sim.py --economy-sim --initial 100 --source 20 --sink 15 --rounds 30
    python prob_and_economy_sim.py --economy-sim --initial 50 --source 10 --growth 0.08 --sink 12 --rounds 25
"""

import argparse
import math
import random
import re
import sys
from typing import List, Tuple, Dict, Any

# 确保在 Windows 控制台下正确输出 UTF-8
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def parse_single_roll(expr: str) -> Tuple[int, int, int]:
    """
    解析类似 '3d6+2', '1d20', '2d10-4' 的表达式
    返回: (num_dice, die_faces, modifier)
    """
    expr = expr.strip().lower()
    pattern = r"^(\d+)d(\d+)(?:([+-])(\d+))?$"
    match = re.match(pattern, expr)
    if not match:
        raise ValueError(f"无法解析掷骰表达式: '{expr}'。有效格式如: 1d20, 3d6+2, 2d8-1")
    
    num_dice = int(match.group(1))
    die_faces = int(match.group(2))
    sign = match.group(3)
    mod_val = int(match.group(4)) if match.group(4) else 0
    modifier = mod_val if sign != "-" else -mod_val

    return num_dice, die_faces, modifier


def roll_dice(num_dice: int, die_faces: int, modifier: int) -> int:
    return sum(random.randint(1, die_faces) for _ in range(num_dice)) + modifier


def simulate_single_dice(expr: str, trials: int = 10000) -> Dict[str, Any]:
    num_dice, die_faces, modifier = parse_single_roll(expr)
    results = [roll_dice(num_dice, die_faces, modifier) for _ in range(trials)]

    mean = sum(results) / trials
    variance = sum((x - mean) ** 2 for x in results) / trials
    std_dev = math.sqrt(variance)

    # 统计频数
    counts: Dict[int, int] = {}
    for r in results:
        counts[r] = counts.get(r, 0) + 1

    return {
        "expr": expr,
        "trials": trials,
        "min": min(results),
        "max": max(results),
        "mean": mean,
        "std_dev": std_dev,
        "distribution": counts
    }


def simulate_versus_dice(expr_a: str, expr_b: str, trials: int = 10000) -> Dict[str, Any]:
    num_a, faces_a, mod_a = parse_single_roll(expr_a)
    num_b, faces_b, mod_b = parse_single_roll(expr_b)

    wins_a = 0
    wins_b = 0
    draws = 0
    diffs = []

    for _ in range(trials):
        r_a = roll_dice(num_a, faces_a, mod_a)
        r_b = roll_dice(num_b, faces_b, mod_b)
        diffs.append(r_a - r_b)
        if r_a > r_b:
            wins_a += 1
        elif r_b > r_a:
            wins_b += 1
        else:
            draws += 1

    return {
        "expr_a": expr_a,
        "expr_b": expr_b,
        "trials": trials,
        "win_rate_a": (wins_a / trials) * 100.0,
        "win_rate_b": (wins_b / trials) * 100.0,
        "draw_rate": (draws / trials) * 100.0,
        "mean_diff": sum(diffs) / trials
    }


def print_ascii_histogram(dist: Dict[int, int], total_trials: int):
    print("\n📊 概率分布直方图 (ASCII Histogram):")
    sorted_keys = sorted(dist.keys())
    max_count = max(dist.values()) if dist else 1

    for val in sorted_keys:
        count = dist[val]
        percentage = (count / total_trials) * 100.0
        bar_len = int((count / max_count) * 40)
        bar = "█" * bar_len
        print(f" {val:3d} | {bar:<40} {percentage:5.2f}% ({count})")


def simulate_economy(initial: float, source_base: float, growth: float, sink_base: float, rounds: int = 30) -> List[Dict[str, Any]]:
    """
    虚拟经济水龙头与沉没口多回合推演
    - initial: 初始资金
    - source_base: 每回合基础产出 (Source)
    - growth: 正反馈成长系数 (滚雪球比例，如 0.05 代表每拥有 100 资源额外增产 5)
    - sink_base: 每回合基础消耗 (Sink)
    - rounds: 推演回合数
    """
    history = []
    current = initial

    for r in range(1, rounds + 1):
        earned = source_base + (current * growth)
        spent = sink_base
        net = earned - spent
        prev = current
        current = max(0.0, current + net)

        history.append({
            "round": r,
            "start": prev,
            "earned": earned,
            "spent": spent,
            "net": net,
            "end": current
        })
    return history


def print_ascii_chart(values: List[float], labels: List[str] = None):
    if not values:
        return
    min_v = min(values)
    max_v = max(values)
    span = max_v - min_v if max_v != min_v else 1.0

    print("\n📈 资源存量演化走势图:")
    height = 10
    width = len(values)

    grid = [[" " for _ in range(width)] for _ in range(height)]
    for col, v in enumerate(values):
        row = int(((v - min_v) / span) * (height - 1))
        row = max(0, min(height - 1, row))
        grid[height - 1 - row][col] = "●"

    for r_idx in range(height):
        lvl = max_v - (r_idx / (height - 1)) * span
        row_str = "".join(grid[r_idx])
        print(f"{lvl:6.1f} | {row_str}")
    print("       +" + "-" * width)
    print(f"        回合 1 {' ' * (width - 8)} 回合 {width}")


def main():
    parser = argparse.ArgumentParser(description="Probability & Virtual Economy Simulator")
    parser.add_argument("--dice", "-d", type=str, help="掷骰表达式 (如 '3d6', '1d20+4', '2d6 vs 1d10')")
    parser.add_argument("--trials", "-t", type=int, default=10000, help="蒙特卡洛模拟次数 (默认 10000)")

    parser.add_argument("--economy-sim", action="store_true", help="运行虚拟经济多回合推演")
    parser.add_argument("--initial", type=float, default=100.0, help="经济初始资金 (默认 100)")
    parser.add_argument("--source", type=float, default=20.0, help="每回合基础产出 Source (默认 20)")
    parser.add_argument("--growth", type=float, default=0.0, help="正反馈滚雪球增产系数 (默认 0.0)")
    parser.add_argument("--sink", type=float, default=15.0, help="每回合基础消耗 Sink (默认 15)")
    parser.add_argument("--rounds", type=int, default=25, help="推演回合数 (默认 25)")

    args = parser.parse_args()

    if args.economy_sim:
        print("=" * 70)
        print("💰 虚拟经济水龙头 (Sources) vs 沉没口 (Sinks) 多回合推演")
        print("=" * 70)
        print(f"⚙️ 初始资金: {args.initial:.1f} | 基础产出: +{args.source:.1f}/轮 | 基础消耗: -{args.sink:.1f}/轮 | 正反馈系数: {args.growth * 100:.1f}%")
        history = simulate_economy(args.initial, args.source, args.growth, args.sink, args.rounds)
        
        ends = [h["end"] for h in history]
        print("-" * 70)
        print(f"第  1 回合结余: {history[0]['end']:8.2f} (净变化: {history[0]['net']:+6.2f})")
        print(f"第 {args.rounds // 2:2d} 回合结余: {history[args.rounds // 2 - 1]['end']:8.2f} (净变化: {history[args.rounds // 2 - 1]['net']:+6.2f})")
        print(f"第 {args.rounds:2d} 回合结余: {history[-1]['end']:8.2f} (净变化: {history[-1]['net']:+6.2f})")
        
        print_ascii_chart(ends)

        # 诊断健康度
        if ends[-1] == 0.0:
            print("\n⚠️ 诊断预警：经济系统陷入【枯竭死锁 (Economic Deadlock)】！玩家资源过早归零。建议增加保底产出或降低初期消耗。")
        elif ends[-1] > args.initial * 5:
            print("\n⚠️ 诊断预警：经济系统发生【恶性通胀 / 滚雪球失控 (Runaway Inflation)】！玩家后期财富过度泛滥。建议引入阶梯式税收或高端沉没口。")
        else:
            print("\n✅ 诊断结论：经济系统处于【动态可控健康区间】。")
        print("=" * 70)

    elif args.dice:
        expr = args.dice.strip()
        if "vs" in expr.lower():
            parts = re.split(r"\s+vs\s+", expr, flags=re.IGNORECASE)
            if len(parts) != 2:
                print("❌ 对抗掷骰格式错误。有效示例: '2d6 vs 1d10'")
                sys.exit(1)
            res = simulate_versus_dice(parts[0], parts[1], args.trials)
            print("=" * 70)
            print(f"⚔️ 蒙特卡洛对抗掷骰模拟: [{res['expr_a']}] VS [{res['expr_b']}] ({res['trials']:,} 次试验)")
            print("=" * 70)
            print(f"   🏆 [{res['expr_a']}] 获胜概率 : {res['win_rate_a']:6.2f}%")
            print(f"   🛡️ [{res['expr_b']}] 获胜概率 : {res['win_rate_b']:6.2f}%")
            print(f"   🤝 平局概率             : {res['draw_rate']:6.2f}%")
            print(f"   📐 平均点数差值 (A - B)  : {res['mean_diff']:+6.2f}")
            print("=" * 70)
        else:
            res = simulate_single_dice(expr, args.trials)
            print("=" * 70)
            print(f"🎲 蒙特卡洛单边掷骰模拟: [{res['expr']}] ({res['trials']:,} 次试验)")
            print("=" * 70)
            print(f"   • 期望平均值 (Mean)  : {res['mean']:.3f}")
            print(f"   • 标准差 (Std Dev)   : {res['std_dev']:.3f}")
            print(f"   • 极值区间 (Min~Max) : {res['min']} ~ {res['max']}")
            print_ascii_histogram(res["distribution"], res["trials"])
            print("=" * 70)
    else:
        # 默认运行示例
        print("ℹ️ 运行示例对抗: '2d6 vs 1d10+1'")
        res = simulate_versus_dice("2d6", "1d10+1", 10000)
        print(f"   [{res['expr_a']}] 胜率: {res['win_rate_a']:.2f}% | [{res['expr_b']}] 胜率: {res['win_rate_b']:.2f}% | 平局: {res['draw_rate']:.2f}%")
        print("\n💡 使用 --help 查看完整参数命令。")


if __name__ == "__main__":
    main()
