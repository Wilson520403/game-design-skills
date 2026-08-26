#!/usr/bin/env python3
"""
Level Design Craft: Rational Metrics & Sawtooth Pacing Analyzer
理性关卡度量衡自动推算器与遭遇战锯齿心流疲劳检测工具。

Usage:
    python level_metrics_and_pacing.py --player_height 1.8
    python level_metrics_and_pacing.py --pacing_curve "25,60,85,20,65,95,30"
    python level_metrics_and_pacing.py --pacing_curve "80,85,90,75,95"
"""

import argparse
import sys
from typing import List, Dict, Any

# 确保在 Windows 控制台下正确输出 UTF-8
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def calculate_rld_metrics(height: float = 1.8) -> Dict[str, float]:
    """
    基于角色身高基准推导工业级关卡白模度量衡
    """
    eye_level = height * 0.9167
    capsule_radius = height * 0.222
    
    # 掩体
    high_cover = height * 1.15  # 完全阻断直射
    low_cover = height * 0.55   # 刚好露头射击与翻越
    
    # 攀爬与位移
    vault_height = height * 0.65       # 极限翻越高度
    ledge_grab_height = height * 1.4   # 极限抓边缘挂墙高度
    crouch_height = height * 0.67      # 蹲伏通道高度
    crawl_height = height * 0.4        # 匍匐钻洞高度

    # 空间通道
    door_width_single = max(1.0, capsule_radius * 2.5 + 0.3)
    combat_corridor_width = max(2.4, capsule_radius * 6.0)
    ceiling_clearance = height * 1.35  # 天花板防镜头穿模高度

    # 楼梯
    stair_riser = 0.18
    stair_tread = 0.30

    return {
        "player_height": height,
        "eye_level": eye_level,
        "capsule_radius": capsule_radius,
        "high_cover": high_cover,
        "low_cover": low_cover,
        "vault_height": vault_height,
        "ledge_grab_height": ledge_grab_height,
        "crouch_height": crouch_height,
        "crawl_height": crawl_height,
        "door_width_single": door_width_single,
        "combat_corridor_width": combat_corridor_width,
        "ceiling_clearance": ceiling_clearance,
        "stair_riser": stair_riser,
        "stair_tread": stair_tread
    }


def analyze_pacing_curve(tensions: List[int]) -> Dict[str, Any]:
    """
    分析关卡张力曲线是否符合锯齿递进 (Sawtooth Progression) 与疲劳预警
    tensions: 各 Section 的张力值 (0 ~ 100)
    """
    if not tensions:
        return {}

    warnings = []
    recommendations = []

    # 1. 疲劳检测：连续高张力 (>=70) 超过 2 处
    consecutive_high = 0
    max_consecutive_high = 0
    for idx, t in enumerate(tensions):
        if t >= 70:
            consecutive_high += 1
            max_consecutive_high = max(max_consecutive_high, consecutive_high)
            if consecutive_high >= 3:
                warnings.append(f"⚠️ 节点 #{idx+1} 触发【疲劳轰炸预警】！连续 {consecutive_high} 个区域张力 >= 70，玩家将在第 8 分钟发生感知疲劳与退游。")
        else:
            consecutive_high = 0

    # 2. 枯燥检测：连续低张力 (<=35) 超过 3 处
    consecutive_low = 0
    for idx, t in enumerate(tensions):
        if t <= 35:
            consecutive_low += 1
            if consecutive_low >= 4:
                warnings.append(f"⚠️ 节点 #{idx+1} 触发【垃圾时间预警】！连续 {consecutive_low} 个区域张力 <= 35，节奏过于平淡。")
        else:
            consecutive_low = 0

    # 3. 关底高潮检测：全局最高张力应当出现在后 30% 区域
    max_val = max(tensions)
    peak_idx = tensions.index(max_val)
    relative_pos = (peak_idx + 1) / len(tensions)

    if relative_pos < 0.6 and len(tensions) >= 4:
        warnings.append(f"⚠️ 关卡高潮过早预警：最高张力出现在进度 {relative_pos*100:.0f}% 处（节点 #{peak_idx+1}），导致关卡后半程反高潮（Anticlimax）。")

    # 4. 释放区检测：每次峰值 (>=80) 后是否有 Cool-down
    for i in range(len(tensions) - 1):
        if tensions[i] >= 80 and tensions[i+1] > 60:
            recommendations.append(f"💡 建议在节点 #{i+1} (张力 {tensions[i]}) 战斗结束后，插入 15~30 秒低压搜刮/叙事呼吸区 (张力降低至 20~35)。")

    is_healthy = len(warnings) == 0

    return {
        "tensions": tensions,
        "peak_value": max_val,
        "peak_node": peak_idx + 1,
        "is_healthy": is_healthy,
        "warnings": warnings,
        "recommendations": recommendations
    }


def print_pacing_waveform(tensions: List[int]):
    print("\n🌊 关卡张力心流波形图 (Pacing Waveform):")
    height = 8
    width = len(tensions)

    grid = [[" " for _ in range(width)] for _ in range(height)]
    for col, v in enumerate(tensions):
        clamped = max(0, min(100, v))
        row = int((clamped / 100.0) * (height - 1))
        grid[height - 1 - row][col] = "▲"

    for r_idx in range(height):
        lvl = int(100 - (r_idx / (height - 1)) * 100)
        row_str = "---".join(grid[r_idx])
        print(f" {lvl:3d}% | {row_str}")
    print("      +" + "----" * width)
    node_labels = "".join([f" #{i+1:<3}" for i in range(width)])
    print(f"       {node_labels}")


def main():
    parser = argparse.ArgumentParser(description="Rational Metrics & Sawtooth Pacing Analyzer")
    parser.add_argument("--player_height", "-H", type=float, default=1.8, help="主角标准身高 (米，默认 1.8)")
    parser.add_argument("--pacing_curve", "-P", type=str, help="关卡各 Section 张力序列 (如 '25,60,85,20,65,95,30')")

    args = parser.parse_args()

    # 1. 打印度量衡
    m = calculate_rld_metrics(args.player_height)
    print("=" * 70)
    print(f"📐 3A 级理性关卡设计 (RLD) 度量衡规范 (基于主角身高 {m['player_height']:.2f}m)")
    print("=" * 70)
    print(f"   • 视平线高度 (Eye Line)        : {m['eye_level']:.2f} m")
    print(f"   • 胶囊体碰撞半径 (Radius)      : {m['capsule_radius']:.2f} m")
    print(f"   • 全身掩体高度 (High Cover)    : {m['high_cover']:.2f} m  (完全遮挡直射火力)")
    print(f"   • 半身掩体高度 (Low Cover)     : {m['low_cover']:.2f} m   (可架枪射击/可翻越)")
    print(f"   • 极限翻越高度 (Vault Height)  : {m['vault_height']:.2f} m")
    print(f"   • 极限抓悬崖高度 (Ledge Grab)  : {m['ledge_grab_height']:.2f} m")
    print(f"   • 钻爬/蹲伏通道净高 (Crouch)   : {m['crouch_height']:.2f} m / {m['crawl_height']:.2f} m")
    print(f"   • 单人门洞最小宽度 (Doorway)   : {m['door_width_single']:.2f} m")
    print(f"   • 交火竞技场走廊宽度           : {m['combat_corridor_width']:.2f} m")
    print(f"   • 天花板防镜头穿模高度         : {m['ceiling_clearance']:.2f} m")
    print(f"   • 标准楼梯踏步 (Riser x Tread) : {m['stair_riser']:.2f}m 高 x {m['stair_tread']:.2f}m 宽")
    print("=" * 70)

    # 2. 曲线心流诊断
    if args.pacing_curve:
        raw_vals = [int(x.strip()) for x in args.pacing_curve.split(",") if x.strip()]
        res = analyze_pacing_curve(raw_vals)
        print_pacing_waveform(res["tensions"])
        print("\n🩺 关卡锯齿心流健康度诊断报告:")
        if res["is_healthy"]:
            print("   ✅ 心流张力曲线健康！完美符合‘波峰高潮 -> 释放呼吸 -> 递进超越’的锯齿递进模型。")
        else:
            for w in res["warnings"]:
                print(f"   {w}")
        for rec in res["recommendations"]:
            print(f"   {rec}")
        print("=" * 70)


if __name__ == "__main__":
    main()
