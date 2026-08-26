#!/usr/bin/env python3
"""
Level Design Craft: Rational Metrics, Jump Kinematics & Sawtooth Pacing Analyzer
理性关卡度量衡自动推算器、跳跃运动学抛物线解算器、遭遇战锯齿心流疲劳检测与多引擎/契约导出工具。

Usage:
    python level_metrics_and_pacing.py --preset fps_3a
    python level_metrics_and_pacing.py --preset metroidvania_2d
    python level_metrics_and_pacing.py --preset souls_arpg
    python level_metrics_and_pacing.py --jump_arc --jump_velocity 12 --gravity_up 35 --gravity_down 60 --speed 8
    python level_metrics_and_pacing.py --pacing_curve "25,60,85,20,65,95,30"
    python level_metrics_and_pacing.py --export_code unity
    python level_metrics_and_pacing.py --export_yaml
"""

import argparse
import json
import math
import os
import re
import sys
from typing import List, Dict, Any, Optional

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

    # 1. 优先尝试标准 JSON 解析
    try:
        return json.loads(raw_text)
    except Exception:
        pass

    # 2. 纯 Python 轻量结构化 YAML 解析器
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
            # 列表元素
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



# ==============================================================================
# 1. 多品类关卡度量衡预设库 (Multi-Genre Metrics Presets)
# ==============================================================================

PRESETS: Dict[str, Dict[str, Any]] = {
    "fps_3a": {
        "name": "3A 拟真第一/第三人称动作射击 (3A FPS/TPS)",
        "description": "适用于《战地》《使命召唤》《最后生还者》《全境封锁》等拟真或写实动作射击。",
        "player_height": 1.80,
        "eye_level": 1.65,
        "capsule_radius": 0.40,
        "high_cover": 2.07,
        "low_cover": 0.99,
        "vault_height": 1.17,
        "ledge_grab_height": 2.52,
        "crouch_height": 1.20,
        "crawl_height": 0.72,
        "door_width_single": 1.30,
        "combat_corridor_width": 2.60,
        "ceiling_clearance": 2.60,
        "stair_riser": 0.18,
        "stair_tread": 0.30,
        "dodge_roll_distance": 0.0,
        "one_way_drop_safe": 3.0,
        "fatal_fall_height": 10.0,
    },
    "souls_arpg": {
        "name": "魂系高压箱庭与动作 RPG (Souls-like ARPG)",
        "description": "适用于《黑暗之魂》《艾尔登法环》《血源诅咒》等强调翻滚躲避、高危窄桥与垂直落差的关卡。",
        "player_height": 1.80,
        "eye_level": 1.65,
        "capsule_radius": 0.45,
        "high_cover": 2.20,
        "low_cover": 1.05,
        "vault_height": 1.00,
        "ledge_grab_height": 2.40,
        "crouch_height": 1.30,
        "crawl_height": 0.80,
        "door_width_single": 1.20,
        "combat_corridor_width": 2.80,
        "ceiling_clearance": 3.20,
        "stair_riser": 0.20,
        "stair_tread": 0.35,
        "dodge_roll_distance": 3.20,
        "one_way_drop_safe": 4.0,
        "fatal_fall_height": 12.0,
        "narrow_plank_width": 0.80,
        "fog_gate_width": 2.60,
        "elevator_radius": 2.00,
    },
    "metroidvania_2d": {
        "name": "2D 银河恶魔城与平台动作 (2D Metroidvania)",
        "description": "适用于《空洞骑士》《银河战士》《蔚蓝》《奥日》等强调跳跃精度、能力锁与穿透平台的横版关卡。",
        "player_height": 1.80,
        "eye_level": 1.55,
        "capsule_radius": 0.35,
        "high_cover": 2.00,
        "low_cover": 0.90,
        "vault_height": 1.20,
        "ledge_grab_height": 2.40,
        "crouch_height": 0.90,
        "crawl_height": 0.50,
        "door_width_single": 1.20,
        "combat_corridor_width": 4.00,
        "ceiling_clearance": 2.40,
        "stair_riser": 0.50,
        "stair_tread": 0.50,
        "dodge_roll_distance": 4.50,
        "one_way_drop_safe": 8.0,
        "fatal_fall_height": 999.0,
        "wall_jump_gap_min": 2.40,
        "wall_jump_gap_max": 4.00,
        "one_way_platform_thickness": 0.20,
    },
    "tactical_cqb": {
        "name": "近距离战术室内作战 (Tactical CQB)",
        "description": "适用于《彩虹六号》《Ready or Not》《SWAT》等强调切角转弯、致命漏斗（Fatal Funnel）与门洞战术的关卡。",
        "player_height": 1.80,
        "eye_level": 1.65,
        "capsule_radius": 0.40,
        "high_cover": 2.10,
        "low_cover": 1.00,
        "vault_height": 1.10,
        "ledge_grab_height": 2.20,
        "crouch_height": 1.20,
        "crawl_height": 0.65,
        "door_width_single": 1.10,
        "combat_corridor_width": 2.20,
        "ceiling_clearance": 2.60,
        "stair_riser": 0.18,
        "stair_tread": 0.28,
        "dodge_roll_distance": 0.0,
        "one_way_drop_safe": 2.5,
        "fatal_fall_height": 8.0,
        "fatal_funnel_radius": 3.0,
        "breach_clearance_distance": 4.0,
    }
}


def calculate_rld_metrics(height: float = 1.8, preset_name: Optional[str] = None) -> Dict[str, Any]:
    """
    基于角色身高基准或预设模板推导工业级关卡白模度量衡
    """
    if preset_name and preset_name in PRESETS:
        base = dict(PRESETS[preset_name])
        scale = height / 1.80
        for k in list(base.keys()):
            if isinstance(base[k], (int, float)) and k not in ["fatal_fall_height", "stair_riser", "stair_tread"]:
                base[k] = round(base[k] * scale, 2)
        base["player_height"] = height
        return base

    eye_level = round(height * 0.9167, 2)
    capsule_radius = round(height * 0.222, 2)
    high_cover = round(height * 1.15, 2)
    low_cover = round(height * 0.55, 2)
    vault_height = round(height * 0.65, 2)
    ledge_grab_height = round(height * 1.40, 2)
    crouch_height = round(height * 0.67, 2)
    crawl_height = round(height * 0.40, 2)
    door_width_single = round(max(1.0, capsule_radius * 2.5 + 0.3), 2)
    combat_corridor_width = round(max(2.4, capsule_radius * 6.0), 2)
    ceiling_clearance = round(height * 1.35, 2)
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
        "stair_tread": stair_tread,
        "one_way_drop_safe": round(height * 1.8, 2),
        "fatal_fall_height": round(height * 5.5, 2)
    }


# ==============================================================================
# 2. 跳跃运动学与抛物线平台间距求解器 (Jump Kinematics & Arc Solver)
# ==============================================================================

def solve_jump_arc_metrics(
    jump_velocity: float = 12.0,
    gravity_up: float = 35.0,
    gravity_down: float = 60.0,
    speed: float = 8.0,
    jump_height: Optional[float] = None,
    time_to_apex: Optional[float] = None
) -> Dict[str, Any]:
    """
    根据运动学参数计算跳跃抛物线轨迹、极限水平跨度与安全平台间距
    支持直接输入初速度/重力，或根据任天堂风格的高度/滞空时间反推。
    """
    if jump_height is not None and time_to_apex is not None and time_to_apex > 0:
        jump_velocity = 2.0 * jump_height / time_to_apex
        gravity_up = 2.0 * jump_height / (time_to_apex ** 2)
        gravity_down = gravity_up * 1.8

    if jump_velocity <= 0 or gravity_up <= 0 or gravity_down <= 0 or speed <= 0:
        raise ValueError("跳跃初速度、重力与水平移速必须为严格正数。")

    t_apex = jump_velocity / gravity_up
    max_height = (jump_velocity ** 2) / (2.0 * gravity_up)
    t_fall = math.sqrt((2.0 * max_height) / gravity_down)
    t_air = t_apex + t_fall

    span_normal = round(speed * t_air, 2)
    span_sprint = round((speed * 1.3) * t_air, 2)
    span_safe = round(span_normal * 0.80, 2)
    span_hardcore = round(span_normal * 0.95, 2)

    span_drop_2m = round(speed * (t_apex + math.sqrt((2.0 * (max_height + 2.0)) / gravity_down)), 2)
    span_drop_4m = round(speed * (t_apex + math.sqrt((2.0 * (max_height + 4.0)) / gravity_down)), 2)

    return {
        "jump_velocity": round(jump_velocity, 2),
        "gravity_up": round(gravity_up, 2),
        "gravity_down": round(gravity_down, 2),
        "speed": round(speed, 2),
        "max_jump_height": round(max_height, 2),
        "time_to_apex": round(t_apex, 3),
        "time_fall": round(t_fall, 3),
        "total_air_time": round(t_air, 3),
        "span_normal": span_normal,
        "span_sprint": span_sprint,
        "span_safe": span_safe,
        "span_hardcore": span_hardcore,
        "span_drop_2m": span_drop_2m,
        "span_drop_4m": span_drop_4m
    }


def render_ascii_jump_arc(arc: Dict[str, Any]) -> str:
    """
    渲染跳跃抛物线与关卡平台间距 ASCII 示意图
    """
    lines = [
        "   高度 Y (m)",
        f"     ^  顶点 H_max = {arc['max_jump_height']:.2f}m (t_apex = {arc['time_to_apex']:.2f}s)",
        "     |            ★",
        "     |         .  '  .",
        "     |       .         .",
        "     |     /             \\   (下落加速 g_down = {:.1f}m/s²)".format(arc['gravity_down']),
        "     |   /                 \\",
        "     |  /                   \\",
        "     +=[起跳平台]=============\\====[安全平台]======[极限平台]====> 水平 X (m)",
        f"        x = 0m                     x = {arc['span_safe']:.2f}m        x = {arc['span_normal']:.2f}m (冲刺: {arc['span_sprint']:.2f}m)",
        "                                   [安全宽容带 80%]   [极限跨度 100%]"
    ]
    return "\n".join(lines)


# ==============================================================================
# 3. 转角遭遇与视距反应时间求解器 (Reaction & Sightlines)
# ==============================================================================

def solve_reaction_distance(speed: float = 6.0, reaction_time: float = 0.35) -> Dict[str, Any]:
    """
    计算盲区转角遭遇反应距离与安全防线缓冲区
    """
    reaction_dist = round(speed * reaction_time, 2)
    skid_dist = round((speed ** 2) / (2 * 15.0), 2)
    safe_buffer_dist = round(reaction_dist + skid_dist + 1.5, 2)

    return {
        "run_speed": speed,
        "reaction_time_sec": reaction_time,
        "reaction_distance_m": reaction_dist,
        "skid_braking_distance_m": skid_dist,
        "safe_corner_buffer_m": safe_buffer_dist
    }


# ==============================================================================
# 4. 张力曲线与心流疲劳诊断器 (Sawtooth Pacing Analyzer)
# ==============================================================================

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

    # 3. 关底高潮检测：全局最高张力应当出现在后 40% 区域
    max_val = max(tensions)
    peak_idx = tensions.index(max_val)
    relative_pos = (peak_idx + 1) / len(tensions)

    if relative_pos < 0.6 and len(tensions) >= 4:
        warnings.append(f"⚠️ 关卡高潮过早预警：最高张力出现在进度 {relative_pos*100:.0f}% 处（节点 #{peak_idx+1}），导致关卡后半程反高潮（Anticlimax）。")

    # 4. 全局平淡心流检测 (Flat Pacing / Lack of Climax)
    if len(tensions) >= 3 and max_val < 50:
        warnings.append(f"⚠️ 全局平淡预警：关卡全局最高张力仅为 {max_val} (< 50)，缺乏核心危机或情绪高潮点（建议引入【#35 挑战透镜】或【#44 难度透镜】强化峰值体验）。")

    # 5. 断崖式难度跳变检测 (Erratic Spike)
    for i in range(len(tensions) - 1):
        diff = tensions[i+1] - tensions[i]
        if diff >= 60:
            recommendations.append(f"💡 节点 #{i+1} -> #{i+2} 存在断崖式张力跳变 (+{diff} 点: {tensions[i]} -> {tensions[i+1]})，建议增加前置微型遭遇战或环境预警铺垫。")

    # 6. 释放区检测：每次峰值 (>=80) 后是否有 Cool-down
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


# ==============================================================================
# 5. 代码生成与标准流水线契约 (Code Generation & Pipeline Contracts)
# ==============================================================================

def generate_unity_csharp_gizmo(metrics: Dict[str, Any], arc: Optional[Dict[str, Any]] = None) -> str:
    """
    生成 Unity C# 关卡度量衡可视化 Gizmos 脚本
    """
    h_player = metrics.get("player_height", 1.80)
    r_capsule = metrics.get("capsule_radius", 0.40)
    h_high_cov = metrics.get("high_cover", 2.07)
    h_low_cov = metrics.get("low_cover", 0.99)
    w_door = metrics.get("door_width_single", 1.30)
    w_corridor = metrics.get("combat_corridor_width", 2.60)

    span_safe = arc["span_safe"] if arc else 4.0
    span_max = arc["span_normal"] if arc else 5.0

    return f"""// ==============================================================================
// Auto-generated by Level Design Craft (Rational Level Design Metrics Gizmo)
// 挂载至 Unity 关卡白模场景中的任一 GameObject 即可在 Scene 视图直观显示度量衡线框
// ==============================================================================

using UnityEngine;

[ExecuteInEditMode]
public class LevelMetricsGizmo : MonoBehaviour
{{
    [Header("度量衡标准 (RLD Metrics)")]
    public float playerHeight = {h_player:0.2f}f;
    public float capsuleRadius = {r_capsule:0.2f}f;
    public float highCoverHeight = {h_high_cov:0.2f}f;
    public float lowCoverHeight = {h_low_cov:0.2f}f;
    public float doorwayWidth = {w_door:0.2f}f;
    public float combatCorridorWidth = {w_corridor:0.2f}f;

    [Header("跳跃平台极限间距")]
    public float safeJumpSpan = {span_safe:0.2f}f;
    public float maxJumpSpan = {span_max:0.2f}f;

    [Header("调试显示开关")]
    public bool drawPlayerCapsule = true;
    public bool drawCoverTemplates = true;
    public bool drawJumpSpanRuler = true;

    private void OnDrawGizmos()
    {{
        Vector3 pos = transform.position;

        // 1. 绘制主角胶囊体
        if (drawPlayerCapsule)
        {{
            Gizmos.color = Color.green;
            Vector3 center = pos + Vector3.up * (playerHeight * 0.5f);
            Gizmos.DrawWireCube(center, new Vector3(capsuleRadius * 2f, playerHeight, capsuleRadius * 2f));
        }}

        // 2. 绘制高低掩体参考盒
        if (drawCoverTemplates)
        {{
            // 低掩体 (黄)
            Gizmos.color = Color.yellow;
            Vector3 lowCenter = pos + Vector3.right * 1.5f + Vector3.up * (lowCoverHeight * 0.5f);
            Gizmos.DrawWireCube(lowCenter, new Vector3(1.0f, lowCoverHeight, 0.4f));

            // 高掩体 (蓝)
            Gizmos.color = Color.cyan;
            Vector3 highCenter = pos + Vector3.right * 3.0f + Vector3.up * (highCoverHeight * 0.5f);
            Gizmos.DrawWireCube(highCenter, new Vector3(1.0f, highCoverHeight, 0.4f));
        }}

        // 3. 绘制跳跃跨度标尺
        if (drawJumpSpanRuler)
        {{
            Gizmos.color = Color.magenta;
            Gizmos.DrawLine(pos, pos + Vector3.forward * safeJumpSpan);
            Gizmos.color = Color.red;
            Gizmos.DrawLine(pos + Vector3.forward * safeJumpSpan, pos + Vector3.forward * maxJumpSpan);
        }}
    }}
}}
"""


def generate_pipeline_yaml_payload(
    metrics: Dict[str, Any],
    pacing: Optional[Dict[str, Any]] = None,
    arc: Optional[Dict[str, Any]] = None,
    topology_type: str = "Wide-Linear with Hub & Loopback Shortcuts"
) -> str:
    """
    生成标准 Contract 3 数据契约 (SpatialTopologyAndEncounters)
    """
    h_p = metrics.get("player_height", 1.80)
    h_cov = metrics.get("high_cover", 2.07)
    l_cov = metrics.get("low_cover", 0.99)
    w_door = metrics.get("door_width_single", 1.30)
    tensions = pacing["tensions"] if pacing else [25, 60, 85, 20, 65, 95, 30]

    jump_block = ""
    if arc:
        jump_block = f"""
  jump_kinematics:
    max_jump_height: {arc['max_jump_height']}
    safe_span_m: {arc['span_safe']}
    max_span_m: {arc['span_normal']}
    sprint_span_m: {arc['span_sprint']}"""

    return f"""payload_type: SpatialTopologyAndEncounters
version: "1.1"
topology_type: "{topology_type}"
metrics_standards:
  player_height: {h_p}
  high_cover: {h_cov}
  low_cover: {l_cov}
  doorway_width: {w_door}{jump_block}
encounter_arenas:
  - arena_id: "Section_Encounter_Alpha"
    tension_score: 85
    flanking_routes: 3
    high_ground_perches: 2
    cooldown_valley_after: "20s safe loot room (Tension 25)"
sawtooth_pacing_sequence: {tensions}
"""


# ==============================================================================
# 6. 主执行入口 (CLI Entrypoint)
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(description="Level Design Craft: Rational Metrics, Kinematics & Pacing Analyzer")
    parser.add_argument("--preset", choices=list(PRESETS.keys()), help="选择预设游戏品类 (fps_3a, souls_arpg, metroidvania_2d, tactical_cqb)")
    parser.add_argument("--player_height", "-H", type=float, default=1.80, help="主角标准身高 (米，默认 1.8)")
    parser.add_argument("--pacing_curve", "-P", type=str, help="关卡各 Section 张力序列 (如 '25,60,85,20,65,95,30')")

    # 双向契约管道输入
    parser.add_argument("--from-payload", "--from_payload", "-i", type=str, help="从文件路径、原始字符串或 stdin ('-') 载入上游标准契约 YAML/JSON 载荷")

    # 跳跃动力学
    parser.add_argument("--jump_arc", action="store_true", help="开启跳跃抛物线与平台间距解算")
    parser.add_argument("--jump_velocity", type=float, default=12.0, help="起跳初速度 v0 (m/s)")
    parser.add_argument("--gravity_up", type=float, default=35.0, help="上升重力 g_up (m/s^2)")
    parser.add_argument("--gravity_down", type=float, default=60.0, help="下落重力 g_down (m/s^2)")
    parser.add_argument("--speed", type=float, default=8.0, help="水平奔跑速度 (m/s)")
    parser.add_argument("--jump_height", type=float, help="指定跳跃高度 (米，用于任天堂式手感反推)")
    parser.add_argument("--time_to_apex", type=float, help="指定滞空上升时间 (秒，用于任天堂式手感反推)")

    # 转角视距
    parser.add_argument("--reaction_check", action="store_true", help="检测转角盲区反应距离")

    # 导出 (支持中划线与下划线别名)
    parser.add_argument("--export-code", "--export_code", choices=["unity", "none"], default="none", help="导出引擎白模代码 (unity)")
    parser.add_argument("--export-yaml", "--export_yaml", action="store_true", help="导出流水线标准 YAML Payload")
    parser.add_argument("--export-json", "--export_json", action="store_true", help="导出 JSON 数据")

    args = parser.parse_args()

    # 处理双向管道输入
    loaded_payload = None
    if args.from_payload:
        loaded_payload = parse_payload_data(args.from_payload)
        if loaded_payload:
            p_type = loaded_payload.get("payload_type", "Unknown")
            print(f"📥 成功载入上游契约载荷 [{p_type}]")

            # 提取动力学参数 (ToyAndKinematics 契约 2)
            kp = loaded_payload.get("kinematics_parameters") or loaded_payload.get("jump_kinematics") or {}
            vert = kp.get("vertical", {}) if isinstance(kp.get("vertical"), dict) else kp
            horiz = kp.get("horizontal", {}) if isinstance(kp.get("horizontal"), dict) else kp

            jump_h = vert.get("jump_height_m") or vert.get("jump_height") or kp.get("jump_height")
            if jump_h is not None:
                args.jump_height = float(jump_h)
                args.jump_arc = True

            apex_t = vert.get("time_to_apex_s") or vert.get("time_to_apex") or kp.get("time_to_apex")
            if apex_t is not None:
                args.time_to_apex = float(apex_t)
                args.jump_arc = True

            spd = horiz.get("max_speed_mps") or horiz.get("max_speed") or horiz.get("speed") or kp.get("speed")
            if spd is not None:
                args.speed = float(spd)

            if "jump_velocity_mps" in vert or "jump_velocity" in vert or "jump_velocity" in kp:
                args.jump_velocity = float(vert.get("jump_velocity_mps") or vert.get("jump_velocity") or kp.get("jump_velocity"))
            if "gravity_up_mps2" in vert or "gravity_up" in vert or "gravity_up" in kp:
                args.gravity_up = float(vert.get("gravity_up_mps2") or vert.get("gravity_up") or kp.get("gravity_up"))
            if "gravity_down_mps2" in vert or "gravity_down" in vert or "gravity_down" in kp:
                args.gravity_down = float(vert.get("gravity_down_mps2") or vert.get("gravity_down") or kp.get("gravity_down"))

            # 提取度量衡标准
            ms = loaded_payload.get("metrics_standards", {})
            if "player_height" in ms:
                args.player_height = float(ms["player_height"])

            # 提取心流张力序列
            if "sawtooth_pacing_sequence" in loaded_payload and not args.pacing_curve:
                seq = loaded_payload["sawtooth_pacing_sequence"]
                if isinstance(seq, list):
                    args.pacing_curve = ",".join(str(x) for x in seq)

    # 1. 计算度量衡
    m = calculate_rld_metrics(args.player_height, args.preset)
    preset_title = PRESETS[args.preset]["name"] if args.preset else f"通用标准模型 (身高 {args.player_height:.2f}m)"

    print("=" * 75)
    print(f"📐 关卡设计度量衡规范 (RLD Metrics) - 【{preset_title}】")
    print("=" * 75)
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
    print(f"   • 安全单向跌落高度             : {m.get('one_way_drop_safe', 3.0):.2f} m")
    if "dodge_roll_distance" in m and m["dodge_roll_distance"] > 0:
        print(f"   • 翻滚/闪避横向跨度 (Dodge)    : {m['dodge_roll_distance']:.2f} m")
    if "narrow_plank_width" in m:
        print(f"   • 危险独木桥/窄道宽度          : {m['narrow_plank_width']:.2f} m")
    if "wall_jump_gap_min" in m:
        print(f"   • 攀墙跳横向间距 (Wall-Jump)   : {m['wall_jump_gap_min']:.2f}m ~ {m['wall_jump_gap_max']:.2f}m")
    print("=" * 75)

    # 2. 跳跃抛物线推算
    arc_data = None
    if args.jump_arc or args.jump_height:
        arc_data = solve_jump_arc_metrics(
            jump_velocity=args.jump_velocity,
            gravity_up=args.gravity_up,
            gravity_down=args.gravity_down,
            speed=args.speed,
            jump_height=args.jump_height,
            time_to_apex=args.time_to_apex
        )
        print("\n🦘 跳跃运动学抛物线与关卡平台跨度推算 (Jump Arc Solver):")
        print(render_ascii_jump_arc(arc_data))
        print(f"   • 最大跳跃高度 (Max Height)    : {arc_data['max_jump_height']:.2f} m")
        print(f"   • 上升/下落/总滞空时间         : {arc_data['time_to_apex']:.2f}s (升) + {arc_data['time_fall']:.2f}s (降) = {arc_data['total_air_time']:.2f}s")
        print(f"   • 平地常规跳跃极限跨度 (Max)   : {arc_data['span_normal']:.2f} m")
        print(f"   • 平台跳跃安全推荐间距 (Safe)  : {arc_data['span_safe']:.2f} m (保留 20% 容错宽容带)")
        print(f"   • 冲刺起跳跨度 (Sprint Jump)   : {arc_data['span_sprint']:.2f} m")
        print(f"   • 下落 2m 落差延伸跳跃跨度     : {arc_data['span_drop_2m']:.2f} m")
        print("=" * 75)

    # 3. 转角反应视距推算
    if args.reaction_check:
        react_data = solve_reaction_distance(args.speed)
        print("\n👀 转角盲区反应视距分析 (Reaction & Sightlines):")
        print(f"   • 玩家移动速度                 : {react_data['run_speed']:.2f} m/s")
        print(f"   • 生理反应滞后距离 (350ms)     : {react_data['reaction_distance_m']:.2f} m")
        print(f"   • 紧急制动刹车滑行距离         : {react_data['skid_braking_distance_m']:.2f} m")
        print(f"   • 推荐盲区转角安全缓冲间距     : {react_data['safe_corner_buffer_m']:.2f} m (防止开门杀)")
        print("=" * 75)

    # 4. 曲线心流诊断
    pacing_res = None
    if args.pacing_curve:
        raw_vals = [int(x.strip()) for x in args.pacing_curve.split(",") if x.strip()]
        pacing_res = analyze_pacing_curve(raw_vals)
        print_pacing_waveform(pacing_res["tensions"])
        print("\n🩺 关卡锯齿心流健康度诊断报告:")
        if pacing_res["is_healthy"]:
            print("   ✅ 心流张力曲线健康！完美符合‘波峰高潮 -> 释放呼吸 -> 递进超越’的锯齿递进模型。")
        else:
            for w in pacing_res["warnings"]:
                print(f"   {w}")
        for rec in pacing_res["recommendations"]:
            print(f"   {rec}")
        print("=" * 75)

    # 5. 代码与数据导出
    if args.export_code == "unity":
        code = generate_unity_csharp_gizmo(m, arc_data)
        print("\n📦 [Unity C# Gizmo] 生成代码:")
        print(code)

    if args.export_yaml:
        yaml_out = generate_pipeline_yaml_payload(m, pacing_res, arc_data)
        print("\n📋 [Pipeline Contract 3 YAML] 生成数据:")
        print(yaml_out)

    if args.export_json:
        export_dict = {
            "metrics": m,
            "jump_arc": arc_data,
            "pacing": pacing_res
        }
        print("\n📋 [JSON Data]:")
        print(json.dumps(export_dict, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

