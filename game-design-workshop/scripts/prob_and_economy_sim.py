#!/usr/bin/env python3
"""
Game Design Workshop: Advanced Probability & Virtual Economy Simulator
《游戏设计梦工厂》高级纸面原型蒙特卡洛掷骰期望模拟器、多玩家虚拟经济动力学与基尼系数推演工具。

Usage:
    # 基础与高级掷骰模拟
    python prob_and_economy_sim.py --dice "4d6k3"
    python prob_and_economy_sim.py --dice "6d6>=4"
    python prob_and_economy_sim.py --dice "2d6!"
    python prob_and_economy_sim.py --dice "1d20adv vs 1d20" --trials 20000

    # 单玩家经济系统推演与死锁/通胀检测
    python prob_and_economy_sim.py --economy-sim --initial 100 --source 20 --sink 15 --rounds 30
    python prob_and_economy_sim.py --economy-sim --initial 50 --source 10 --growth 0.08 --sink 12 --rounds 25

    # 多人经济对抗与正反馈滚雪球/基尼系数监测
    python prob_and_economy_sim.py --economy-multiplayer --rounds 25

    # 导出流水线标准 YAML 载荷契约
    python prob_and_economy_sim.py --export-payload
"""

import argparse
import json
import math
import os
import random
import re
import sys
from typing import List, Tuple, Dict, Any, Optional

# 确保在 Windows 控制台下正确输出 UTF-8
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def parse_payload_data(source: str) -> Dict[str, Any]:
    """
    零第三方依赖解析 YAML / JSON 格式的流水线标准契约 (Data Payload)
    source 支持文件路径、stdin 标识符 '-' 或原始 YAML/JSON 字符串。
    """
    raw_text = source
    if source == "-":
        raw_text = sys.stdin.read()
    elif os.path.isfile(source):
        with open(source, "r", encoding="utf-8") as f:
            raw_text = f.read()

    raw_text = raw_text.strip()
    if not raw_text:
        return {}

    try:
        return json.loads(raw_text)
    except Exception:
        pass

    result: Dict[str, Any] = {}
    lines = raw_text.splitlines()

    def parse_val(v_str: str) -> Any:
        v = v_str.strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            return v[1:-1]
        if v.lower() == "true":
            return True
        if v.lower() == "false":
            return False
        if v.lower() in ("null", "none", "~"):
            return None
        if v.startswith("[") and v.endswith("]"):
            items = v[1:-1].split(",")
            return [parse_val(it) for it in items if it.strip()]
        try:
            if "." in v or "e" in v.lower():
                return float(v)
            return int(v)
        except ValueError:
            return v

    stack: List[tuple] = [(-1, result)]

    for line in lines:
        clean = line.rstrip()
        if not clean or clean.strip().startswith("#"):
            continue

        indent = len(clean) - len(clean.lstrip())
        stripped = clean.strip()

        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()

        target = stack[-1][1]

        if stripped.startswith("- "):
            item_str = stripped[2:].strip()
            if isinstance(target, list):
                target.append(parse_val(item_str))
            continue

        if ":" in stripped:
            key_part, _, val_part = stripped.partition(":")
            key = key_part.strip().strip('"').strip("'")
            val_part = val_part.strip()

            if not val_part:
                sub: Dict[str, Any] = {}
                if isinstance(target, dict):
                    target[key] = sub
                    stack.append((indent, sub))
            else:
                if isinstance(target, dict):
                    target[key] = parse_val(val_part)

    return result



def parse_single_roll(expr: str) -> Dict[str, Any]:
    """
    解析丰富的掷骰表达式：
    - 基础: '3d6', '1d20+4', 'd20', 'd6+2', '2d10-3'
    - 优势/劣势: '1d20adv', 'd20adv', '1d20dis', 'd20dis'
    - 取最高/最低: '4d6k3' (keep highest 3), '4d6kl1' (keep lowest 1)
    - 骰池成功数: '6d6>=4', '5d10>=7', 'd6>=4'
    - 爆炸骰: '2d6!', 'd6!', '1d10!+2'
    返回解析字典 spec
    """
    original_expr = expr.strip()
    clean_expr = re.sub(r"\s+", "", original_expr.lower())

    # 1. 检查骰池成功数模式 (e.g. 6d6>=4, 5d10>=7, d6>=4)
    pool_match = re.match(r"^(?:(\d+))?d(\d+)>=\s*(\d+)$", clean_expr)
    if pool_match:
        num = int(pool_match.group(1)) if pool_match.group(1) else 1
        faces = int(pool_match.group(2))
        return {
            "type": "pool_success",
            "num_dice": num,
            "die_faces": faces,
            "target_num": int(pool_match.group(3)),
            "expr": original_expr,
        }

    # 2. 检查优势/劣势模式 (e.g. 1d20adv, d20adv, 1d20dis)
    adv_match = re.match(r"^(?:(\d+))?d(\d+)(adv|dis)(?:([+-])(\d+))?$", clean_expr)
    if adv_match:
        num = int(adv_match.group(1)) if adv_match.group(1) else 1
        faces = int(adv_match.group(2))
        mode = adv_match.group(3)
        sign = adv_match.group(4)
        mod_val = int(adv_match.group(5)) if adv_match.group(5) else 0
        modifier = mod_val if sign != "-" else -mod_val
        return {
            "type": "advantage" if mode == "adv" else "disadvantage",
            "num_dice": num,
            "die_faces": faces,
            "modifier": modifier,
            "expr": original_expr,
        }

    # 3. 检查取最高/最低模式 (e.g. 4d6k3, 4d6kl1)
    keep_match = re.match(r"^(?:(\d+))?d(\d+)k(l)?(\d+)(?:([+-])(\d+))?$", clean_expr)
    if keep_match:
        num = int(keep_match.group(1)) if keep_match.group(1) else 1
        faces = int(keep_match.group(2))
        is_lowest = keep_match.group(3) == "l"
        keep_count = int(keep_match.group(4))
        if keep_count > num:
            raise ValueError(f"保留骰子数 ({keep_count}) 不能大于投掷总数 ({num})")
        sign = keep_match.group(5)
        mod_val = int(keep_match.group(6)) if keep_match.group(6) else 0
        modifier = mod_val if sign != "-" else -mod_val
        return {
            "type": "keep_lowest" if is_lowest else "keep_highest",
            "num_dice": num,
            "die_faces": faces,
            "keep_count": keep_count,
            "modifier": modifier,
            "expr": original_expr,
        }

    # 4. 检查爆炸骰模式 (e.g. 2d6!, d6!, 1d10!+3)
    explode_match = re.match(r"^(?:(\d+))?d(\d+)!(?:([+-])(\d+))?$", clean_expr)
    if explode_match:
        num = int(explode_match.group(1)) if explode_match.group(1) else 1
        faces = int(explode_match.group(2))
        sign = explode_match.group(3)
        mod_val = int(explode_match.group(4)) if explode_match.group(4) else 0
        modifier = mod_val if sign != "-" else -mod_val
        return {
            "type": "exploding",
            "num_dice": num,
            "die_faces": faces,
            "modifier": modifier,
            "expr": original_expr,
        }

    # 5. 基础掷骰模式 (e.g. 3d6, d20, 1d20+5, d6-2)
    base_match = re.match(r"^(?:(\d+))?d(\d+)(?:([+-])(\d+))?$", clean_expr)
    if base_match:
        num = int(base_match.group(1)) if base_match.group(1) else 1
        faces = int(base_match.group(2))
        sign = base_match.group(3)
        mod_val = int(base_match.group(4)) if base_match.group(4) else 0
        modifier = mod_val if sign != "-" else -mod_val
        return {
            "type": "standard",
            "num_dice": num,
            "die_faces": faces,
            "modifier": modifier,
            "expr": original_expr,
        }

    raise ValueError(
        f"无法解析掷骰表达式: '{expr}'。\n"
        f"支持格式示例:\n"
        f"  - 基础: 1d20, d20, 3d6+2, d8-1\n"
        f"  - 优势/劣势: 1d20adv, d20adv, 1d20dis\n"
        f"  - 取高/低: 4d6k3 (取最高3个), 4d6kl1 (取最低1个)\n"
        f"  - 骰池成功数: 6d6>=4, d6>=4, 5d10>=7\n"
        f"  - 爆炸骰: 2d6!, d6!, 1d10!+2"
    )


def roll_single_die_exploding(faces: int, max_depth: int = 20) -> int:
    """单颗骰子投掷，若达到最大值则继续爆炸投掷"""
    total = 0
    depth = 0
    while depth < max_depth:
        val = random.randint(1, faces)
        total += val
        depth += 1
        if val != faces:
            break
    return total


def execute_roll(spec: Dict[str, Any]) -> int:
    """根据解析出来的 spec 执行一次随机掷骰并返回结果数值"""
    roll_type = spec["type"]
    num = spec["num_dice"]
    faces = spec["die_faces"]

    if roll_type == "standard":
        return sum(random.randint(1, faces) for _ in range(num)) + spec["modifier"]

    elif roll_type == "advantage":
        # 投掷两次取最大
        r1 = sum(random.randint(1, faces) for _ in range(num))
        r2 = sum(random.randint(1, faces) for _ in range(num))
        return max(r1, r2) + spec["modifier"]

    elif roll_type == "disadvantage":
        # 投掷两次取最小
        r1 = sum(random.randint(1, faces) for _ in range(num))
        r2 = sum(random.randint(1, faces) for _ in range(num))
        return min(r1, r2) + spec["modifier"]

    elif roll_type == "keep_highest":
        rolls = [random.randint(1, faces) for _ in range(num)]
        rolls.sort(reverse=True)
        return sum(rolls[:spec["keep_count"]]) + spec["modifier"]

    elif roll_type == "keep_lowest":
        rolls = [random.randint(1, faces) for _ in range(num)]
        rolls.sort()
        return sum(rolls[:spec["keep_count"]]) + spec["modifier"]

    elif roll_type == "exploding":
        return sum(roll_single_die_exploding(faces) for _ in range(num)) + spec["modifier"]

    elif roll_type == "pool_success":
        target = spec["target_num"]
        rolls = [random.randint(1, faces) for _ in range(num)]
        return sum(1 for r in rolls if r >= target)

    else:
        raise ValueError(f"未知掷骰类型: {roll_type}")


def simulate_single_dice(expr: str, trials: int = 10000) -> Dict[str, Any]:
    """对任意合法掷骰表达式进行蒙特卡洛统计"""
    spec = parse_single_roll(expr)
    results = [execute_roll(spec) for _ in range(trials)]
    results.sort()

    mean = sum(results) / trials
    variance = sum((x - mean) ** 2 for x in results) / trials
    std_dev = math.sqrt(variance)

    # 统计频数
    counts: Dict[int, int] = {}
    for r in results:
        counts[r] = counts.get(r, 0) + 1

    # 分位数计算
    def get_percentile(p: float) -> float:
        idx = int(p * (trials - 1))
        return float(results[idx])

    # 计算累积分布 (CDF: P(X >= x))
    sorted_keys = sorted(counts.keys())
    cdf: Dict[int, float] = {}
    running_sum = 0
    for k in reversed(sorted_keys):
        running_sum += counts[k]
        cdf[k] = (running_sum / trials) * 100.0

    return {
        "expr": expr,
        "spec": spec,
        "trials": trials,
        "min": min(results),
        "max": max(results),
        "mean": mean,
        "std_dev": std_dev,
        "p10": get_percentile(0.10),
        "p25": get_percentile(0.25),
        "p50_median": get_percentile(0.50),
        "p75": get_percentile(0.75),
        "p90": get_percentile(0.90),
        "distribution": counts,
        "cdf_ge": cdf,
    }


def simulate_versus_dice(expr_a: str, expr_b: str, trials: int = 10000) -> Dict[str, Any]:
    """对两组掷骰表达式进行对抗模拟"""
    spec_a = parse_single_roll(expr_a)
    spec_b = parse_single_roll(expr_b)

    wins_a = 0
    wins_b = 0
    draws = 0
    diffs = []

    for _ in range(trials):
        r_a = execute_roll(spec_a)
        r_b = execute_roll(spec_b)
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
        "mean_diff": sum(diffs) / trials,
    }


def print_ascii_histogram(dist: Dict[int, int], cdf: Dict[int, float], total_trials: int):
    print("\n📊 概率分布与累积概率表 (Probability & CDF Table):")
    print(f" {'点数':>4} | {'直方图分布':<30} | {'单点概率':>8} | {'P(X >= x)':>10}")
    print(" " + "-" * 62)
    sorted_keys = sorted(dist.keys())
    max_count = max(dist.values()) if dist else 1

    for val in sorted_keys:
        count = dist[val]
        percentage = (count / total_trials) * 100.0
        cdf_prob = cdf.get(val, 0.0)
        bar_len = int((count / max_count) * 28)
        bar = "█" * bar_len
        print(f" {val:4d} | {bar:<28} | {percentage:7.2f}% | {cdf_prob:9.2f}%")


def calculate_gini(wealths: List[float]) -> float:
    """计算贫富差距基尼系数 (0.0 完全平等 ~ 1.0 极端悬殊)"""
    if not wealths or sum(wealths) == 0:
        return 0.0
    n = len(wealths)
    sorted_w = sorted(wealths)
    total = sum(sorted_w)
    numerator = sum((2 * (i + 1) - n - 1) * w for i, w in enumerate(sorted_w))
    return max(0.0, min(1.0, numerator / (n * total)))


def simulate_economy(
    initial: float,
    source_base: float,
    growth: float,
    sink_base: float,
    rounds: int = 30,
    dynamic_sink_scale: float = 0.0,
) -> List[Dict[str, Any]]:
    """
    单实体虚拟经济水龙头与沉没口多回合推演
    - dynamic_sink_scale: 阶梯式递增税收/维护费系数 (sink += current * scale)
    """
    history = []
    current = initial

    for r in range(1, rounds + 1):
        earned = source_base + (current * growth)
        spent = sink_base + (current * dynamic_sink_scale)
        net = earned - spent
        prev = current
        current = max(0.0, current + net)

        history.append({
            "round": r,
            "start": prev,
            "earned": earned,
            "spent": spent,
            "net": net,
            "end": current,
        })
    return history


def simulate_multiplayer_economy(
    players: List[Dict[str, Any]],
    rounds: int = 25,
) -> Dict[str, Any]:
    """
    多玩家对抗经济系统推演与滚雪球差距评估
    players 格式: [{"name": "领跑玩家A", "initial": 120, "source": 20, "growth": 0.08, "sink": 15}, ...]
    """
    current_wealths = [float(p["initial"]) for p in players]
    round_records = []
    gini_history = []

    for r in range(1, rounds + 1):
        round_data = {"round": r, "wealths": {}}
        for idx, p in enumerate(players):
            curr = current_wealths[idx]
            growth = p.get("growth", 0.0)
            earned = p.get("source", 10.0) + (curr * growth)
            spent = p.get("sink", 8.0)
            next_w = max(0.0, curr + earned - spent)
            current_wealths[idx] = next_w
            round_data["wealths"][p["name"]] = next_w

        gini = calculate_gini(current_wealths)
        gini_history.append(gini)
        round_data["gini"] = gini
        round_records.append(round_data)

    max_w = max(current_wealths)
    min_w = min(current_wealths)
    gap_ratio = (max_w / (min_w + 1e-5)) if min_w > 0 else 999.0

    return {
        "rounds": rounds,
        "players": [p["name"] for p in players],
        "final_wealths": {p["name"]: current_wealths[i] for i, p in enumerate(players)},
        "final_gini": gini_history[-1],
        "gini_history": gini_history,
        "lead_gap_ratio": gap_ratio,
        "history": round_records,
    }


def print_ascii_chart(values: List[float]):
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
    print(f"        回合 1 {' ' * (max(0, width - 8))} 回合 {width}")


def generate_pipeline_yaml_payload(
    high_concept: str = "双人合作深海潜水探险与寿司店经营",
    players: str = "2人合作 (Cooperative)",
    primary_obj: str = "捕获深海珍惜食材并维持寿司店五星评级",
    resources: Optional[List[str]] = None,
    rules: Optional[List[str]] = None,
    hypotheses: Optional[List[str]] = None,
) -> str:
    """生成符合 PIPELINE_ROUTING.md 契约 1 标准的数据交换载荷"""
    if resources is None:
        resources = ["氧气存量 (秒)", "鱼叉耐用度", "当日营收金币", "顾客耐心值"]
    if rules is None:
        rules = [
            "氧气耗尽时必须被救援艇捞起，且丢失当日所捕获的 50% 食材",
            "夜间经营必须在 180 秒内完成顾客点餐与出餐匹配",
        ]
    if hypotheses is None:
        hypotheses = [
            "在白盒原型中，潜水员与厨师的信息不对称沟通能产生欢快的紧张协作感",
            "夜间营收收益投入深海装备升级能形成强烈的正向驱动循环",
        ]

    lines = [
        "payload_type: ConceptAndFormalElements",
        "version: \"1.0\"",
        f"high_concept: \"{high_concept}\"",
        "player_experience_goals:",
        "  - \"深海探索的神秘敬畏与未知恐惧\"",
        "  - \"双人默契配合出餐的敏捷成就感\"",
        "formal_elements:",
        f"  players: \"{players}\"",
        f"  primary_objective: \"{primary_obj}\"",
        "  core_rules:",
    ]
    for r in rules:
        lines.append(f"    - \"{r}\"")
    lines.append("  resources:")
    for res in resources:
        lines.append(f"    - \"{res}\"")
    lines.append("  conflict_sources:")
    lines.append("    - \"凶猛海洋肉食掠食者 AI\"")
    lines.append("    - \"挑剔苛刻的 VIP 顾客限时订单\"")
    lines.append("hypotheses_to_test:")
    for h in hypotheses:
        lines.append(f"  - \"{h}\"")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Game Design Workshop: Advanced Probability & Virtual Economy Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--dice", "-d",
        type=str,
        help="掷骰表达式 (支持: '3d6', '4d6k3', '6d6>=4', '1d20adv', '2d6!', '2d6 vs 1d10')",
    )
    parser.add_argument(
        "--trials", "-t",
        type=int,
        default=10000,
        help="蒙特卡洛模拟次数 (默认 10000)",
    )

    # 双向契约管道输入
    parser.add_argument("--from-payload", "--from_payload", "-i", type=str, help="从文件路径、原始字符串或 stdin ('-') 载入上游标准契约 YAML/JSON 载荷")

    parser.add_argument("--economy-sim", action="store_true", help="运行单实体虚拟经济推演")
    parser.add_argument("--economy-multiplayer", action="store_true", help="运行多玩家经济对抗与基尼系数监测")
    parser.add_argument("--export-payload", "--export-yaml", "--export_yaml", action="store_true", help="导出标准流水线 YAML 契约载荷")
    parser.add_argument("--export-json", "--export_json", action="store_true", help="导出 JSON 结构化数据")

    parser.add_argument("--initial", type=float, default=100.0, help="经济初始资金 (默认 100)")
    parser.add_argument("--source", type=float, default=20.0, help="每回合基础产出 Source (默认 20)")
    parser.add_argument("--growth", type=float, default=0.0, help="正反馈滚雪球增产系数 (默认 0.0)")
    parser.add_argument("--sink", type=float, default=15.0, help="每回合基础消耗 Sink (默认 15)")
    parser.add_argument("--dynamic-sink", type=float, default=0.0, help="阶梯式税收/维护费递增系数 (默认 0.0)")
    parser.add_argument("--rounds", type=int, default=25, help="推演回合数 (默认 25)")

    args = parser.parse_args()

    # 处理双向管道输入
    if args.from_payload:
        loaded = parse_payload_data(args.from_payload)
        if loaded:
            p_type = loaded.get("payload_type", "Unknown")
            print(f"📥 成功载入上游契约载荷 [{p_type}]")
            # 若包含 formal_elements / economy 参数，自动提取
            fe = loaded.get("formal_elements", {})
            if "initial_wealth" in fe:
                args.initial = float(fe["initial_wealth"])
            if "source_rate" in fe:
                args.source = float(fe["source_rate"])
            if "sink_rate" in fe:
                args.sink = float(fe["sink_rate"])
            args.economy_sim = True

    if args.export_payload:
        print("=" * 70)
        print("📦 游戏设计流水线标准数据载荷契约 (PIPELINE_ROUTING Contract 1):")
        print("=" * 70)
        payload = generate_pipeline_yaml_payload()
        print(payload)
        print("=" * 70)
        return

    if args.economy_multiplayer:
        print("=" * 70)
        print("👥 多玩家虚拟经济系统对抗推演与贫富差距 (Gini) 监测")
        print("=" * 70)
        players = [
            {"name": "领跑优势方 A", "initial": 120.0, "source": 25.0, "growth": 0.06, "sink": 15.0},
            {"name": "均势普通方 B", "initial": 100.0, "source": 20.0, "growth": 0.02, "sink": 15.0},
            {"name": "受挫落后方 C", "initial": 70.0, "source": 15.0, "growth": 0.00, "sink": 14.0},
        ]
        res = simulate_multiplayer_economy(players, args.rounds)
        if args.export_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return

        print(f"📊 推演回合数: {res['rounds']} | 参战方: {', '.join(res['players'])}")
        print("-" * 70)
        for p_name, w in res["final_wealths"].items():
            print(f"   • {p_name:<12}: 终局资产 = {w:8.2f}")
        print(f"\n   📈 终局基尼系数 (Gini): {res['final_gini']:.3f}")
        print(f"   ⚖️ 首尾贫富倍率差  : {res['lead_gap_ratio']:.2f} 倍")

        if res["final_gini"] > 0.45 or res["lead_gap_ratio"] > 3.5:
            print("\n⚠️ 诊断预警：系统存在【过度正反馈 / 绝望滚雪球】！落后玩家在中后期完全丧失翻盘希望。")
            print("💡 建议：引入针对领跑者的动态负反馈（如排名越高维护费越贵）或为落后玩家提供强力翻盘机制。")
        else:
            print("\n✅ 诊断结论：多方竞争差距处于【可追赶与竞争悬念健康区间】。")
        print("=" * 70)
        return

    if args.economy_sim:
        print("=" * 70)
        print("💰 虚拟经济水龙头 (Sources) vs 沉没口 (Sinks) 多回合推演")
        print("=" * 70)
        print(
            f"⚙️ 初始资金: {args.initial:.1f} | 基础产出: +{args.source:.1f}/轮 | "
            f"基础消耗: -{args.sink:.1f}/轮 | 正反馈系数: {args.growth * 100:.1f}% | 阶梯递增税: {args.dynamic_sink * 100:.1f}%"
        )
        history = simulate_economy(args.initial, args.source, args.growth, args.sink, args.rounds, args.dynamic_sink)

        if args.export_json:
            print(json.dumps({"history": history}, indent=2, ensure_ascii=False))
            return

        ends = [h["end"] for h in history]
        print("-" * 70)
        print(f"第  1 回合结余: {history[0]['end']:8.2f} (净变化: {history[0]['net']:+6.2f})")
        print(f"第 {args.rounds // 2:2d} 回合结余: {history[args.rounds // 2 - 1]['end']:8.2f} (净变化: {history[args.rounds // 2 - 1]['net']:+6.2f})")
        print(f"第 {args.rounds:2d} 回合结余: {history[-1]['end']:8.2f} (净变化: {history[-1]['net']:+6.2f})")

        print_ascii_chart(ends)

        # 诊断健康度
        if ends[-1] == 0.0:
            print("\n⚠️ 诊断预警：经济系统陷入【枯竭死锁 (Economic Deadlock)】！玩家资源过早归零。建议增加保底产出或降低初期消耗。")
        elif ends[-1] > args.initial * 6:
            print("\n⚠️ 诊断预警：经济系统发生【恶性通胀 / 滚雪球失控 (Runaway Inflation)】！玩家后期财富过度泛滥。建议引入阶梯式税收或高端沉没口。")
        else:
            print("\n✅ 诊断结论：经济系统处于【动态可控健康区间】。")
        print("=" * 70)

    elif args.dice:
        expr = args.dice.strip()
        if "vs" in expr.lower():
            parts = re.split(r"\s+vs\s+", expr, flags=re.IGNORECASE)
            if len(parts) != 2:
                print("❌ 对抗掷骰格式错误。有效示例: '2d6 vs 1d10', '1d20adv vs 1d20'")
                sys.exit(1)
            res = simulate_versus_dice(parts[0], parts[1], args.trials)
            if args.export_json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
                return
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
            if args.export_json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
                return
            print("=" * 70)
            print(f"🎲 蒙特卡洛单边掷骰模拟: [{res['expr']}] ({res['trials']:,} 次试验)")
            print("=" * 70)
            print(f"   • 期望平均值 (Mean)  : {res['mean']:.3f} | 中位数 (Median): {res['p50_median']:.1f}")
            print(f"   • 标准差 (Std Dev)   : {res['std_dev']:.3f} | 极值区间: {res['min']} ~ {res['max']}")
            print(f"   • 分位数分布         : P10={res['p10']:.0f} | P25={res['p25']:.0f} | P75={res['p75']:.0f} | P90={res['p90']:.0f}")
            print_ascii_histogram(res["distribution"], res["cdf_ge"], res["trials"])
            print("=" * 70)
    else:
        print("ℹ️ 运行示例: '4d6k3' (Roll 4 Keep 3)")
        res = simulate_single_dice("4d6k3", 10000)
        print(f"   [4d6k3] 期望均值: {res['mean']:.2f} | 极值: {res['min']}~{res['max']} | 中位数: {res['p50_median']:.1f}")
        print("\n💡 使用 --help 查看完整参数命令。")


if __name__ == "__main__":
    main()

