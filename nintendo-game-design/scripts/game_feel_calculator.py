#!/usr/bin/env python3
"""
Nintendo Game Feel & Kinematics Calculator
任天堂手感动力学计算器：跳跃非对称重力反解、水平惯性急刹、输入容错与打击感帧数毫秒换算、ASCII轨迹可视化、多引擎(Unity/Godot/Unreal)代码与YAML标准契约生成器。

Usage:
    python game_feel_calculator.py --height 3.5 --apex_time 0.38 --fall_multiplier 1.8
    python game_feel_calculator.py --height 3.5 --speed 8.0 --acc_time 0.15 --skid_time 0.12 --render-ascii
    python game_feel_calculator.py --height 4.0 --apex_time 0.4 --fps 60 --export-code unity
    python game_feel_calculator.py --height 4.0 --apex_time 0.4 --fps 60 --export-code godot
    python game_feel_calculator.py --height 4.0 --apex_time 0.4 --fps 60 --export-code unreal
    python game_feel_calculator.py --export-payload
"""

import argparse
import json
import math
import os
import sys
from typing import Dict, Any, List, Optional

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



def solve_jump_kinematics(height: float, apex_time: float, fall_multiplier: float = 1.8):
    """
    基于目标跳跃高度与到达顶点时间，反解非对称垂直重力参数
    - height: 期望最大跳跃高度 (单位: 米或格)
    - apex_time: 到达顶点的时间 (单位: 秒)
    - fall_multiplier: 下落重力相比上升重力的倍率 (默认 1.8x，产生马力欧式的干脆下落感)
    """
    if height <= 0 or apex_time <= 0:
        raise ValueError("高度和上升时间必须大于 0")

    # 上升重力: g_up = 2 * H / (t_apex ^ 2)
    gravity_up = (2.0 * height) / (apex_time ** 2)
    # 初始起跳速度: v0 = 2 * H / t_apex
    jump_velocity = (2.0 * height) / apex_time
    # 下落重力: g_down = g_up * fall_multiplier
    gravity_down = gravity_up * fall_multiplier
    # 下落时间: t_fall = sqrt(2 * H / g_down)
    fall_time = math.sqrt((2.0 * height) / gravity_down)
    # 总滞空时间
    total_air_time = apex_time + fall_time
    # 触地瞬时速度: v_impact = sqrt(2 * g_down * H)
    impact_velocity = math.sqrt(2.0 * gravity_down * height)
    # 推荐终端最大下落速度 (防止过快穿模)
    terminal_velocity = impact_velocity * 1.3
    # 推荐小跳初速度截断比例 (松开按键时切断速度至 40% 或直接切换为下落重力)
    short_jump_cut_multiplier = 0.45

    return {
        "height": height,
        "apex_time": apex_time,
        "fall_multiplier": fall_multiplier,
        "jump_velocity": jump_velocity,
        "gravity_up": gravity_up,
        "gravity_down": gravity_down,
        "fall_time": fall_time,
        "total_air_time": total_air_time,
        "impact_velocity": impact_velocity,
        "terminal_velocity": terminal_velocity,
        "short_jump_cut_multiplier": short_jump_cut_multiplier
    }


def solve_horizontal_kinematics(max_speed: float = 8.0, time_to_max: float = 0.15, skid_time: float = 0.12, air_control: float = 0.65):
    """
    计算马力欧式水平奔跑惯性、急刹 (Skid) 与空中操控参数
    - max_speed: 最大奔跑速度 (m/s)
    - time_to_max: 起步加速到最大速度的时间 (s)
    - skid_time: 全速反向打杆/急刹至停稳的时间 (s)
    - air_control: 空中方向控制阻尼系数 (0.0~1.0，越小越保留起跳惯性，越大空中变向越灵敏)
    """
    if max_speed <= 0 or time_to_max <= 0 or skid_time <= 0:
        raise ValueError("速度、加速时间和急刹时间必须大于 0")

    acceleration = max_speed / time_to_max
    skid_deceleration = max_speed / skid_time
    # 急刹滑行距离: S = 0.5 * v * t
    skid_distance = 0.5 * max_speed * skid_time
    # 自然减速停稳时间 (不反向打杆，纯松开摇杆的摩擦阻尼)
    friction_deceleration = acceleration * 0.8
    friction_stop_time = max_speed / friction_deceleration
    friction_stop_distance = 0.5 * max_speed * friction_stop_time

    return {
        "max_speed": max_speed,
        "time_to_max": time_to_max,
        "acceleration": acceleration,
        "skid_time": skid_time,
        "skid_deceleration": skid_deceleration,
        "skid_distance": skid_distance,
        "friction_deceleration": friction_deceleration,
        "friction_stop_time": friction_stop_time,
        "friction_stop_distance": friction_stop_distance,
        "air_control": air_control
    }


def calculate_tolerances(fps: int = 60):
    """计算各帧率下的任天堂隐性容错与打击感黄金参数"""
    frame_duration_ms = 1000.0 / fps

    coyote_time_ms = 83.3  # 约 5 帧 @60fps
    input_buffer_ms = 116.6  # 约 7 帧 @60fps
    light_hitstop_frames = 3
    heavy_hitstop_frames = 8
    screen_shake_frames = 4
    corner_slip_pixels = 4  # 边缘微移像素修正

    return {
        "fps": fps,
        "frame_duration_ms": frame_duration_ms,
        "coyote_time_ms": coyote_time_ms,
        "coyote_time_frames": round(coyote_time_ms / frame_duration_ms),
        "input_buffer_ms": input_buffer_ms,
        "input_buffer_frames": round(input_buffer_ms / frame_duration_ms),
        "light_hitstop_frames": light_hitstop_frames,
        "light_hitstop_ms": light_hitstop_frames * frame_duration_ms,
        "heavy_hitstop_frames": heavy_hitstop_frames,
        "heavy_hitstop_ms": heavy_hitstop_frames * frame_duration_ms,
        "screen_shake_frames": screen_shake_frames,
        "screen_shake_ms": screen_shake_frames * frame_duration_ms,
        "corner_slip_pixels": corner_slip_pixels
    }


def render_ascii_jump_trajectory(k_vert: dict, k_horiz: dict = None, width: int = 56, height: int = 12) -> str:
    """在终端以高对比度 ASCII 字符图直观绘制马力欧非对称跳跃曲线"""
    t_apex = k_vert["apex_time"]
    t_fall = k_vert["fall_time"]
    t_total = k_vert["total_air_time"]
    h_max = k_vert["height"]
    g_up = k_vert["gravity_up"]
    g_down = k_vert["gravity_down"]
    v0 = k_vert["jump_velocity"]

    canvas = [[" " for _ in range(width)] for _ in range(height)]

    # 离散采样轨迹点
    for col in range(width):
        t = (col / (width - 1)) * t_total
        if t <= t_apex:
            y = v0 * t - 0.5 * g_up * (t ** 2)
        else:
            t_rel = t - t_apex
            y = h_max - 0.5 * g_down * (t_rel ** 2)

        y = max(0.0, min(h_max, y))
        row = int((height - 1) - (y / h_max) * (height - 1))
        row = max(0, min(height - 1, row))

        if abs(t - t_apex) < (t_total / width):
            canvas[row][col] = "★"  # 顶点滞空
        elif t < t_apex:
            canvas[row][col] = "▲"  # 上升段 (平缓)
        else:
            canvas[row][col] = "▼"  # 下落段 (陡峭迅猛)

    lines = []
    lines.append(f"   ┌{'─' * width}┐  [高度 Y: {h_max:.1f}m]")
    for r, row in enumerate(canvas):
        y_val = h_max * (1.0 - r / (height - 1))
        tag = f"{y_val:4.1f}m│" if r % 3 == 0 or r == height - 1 else "     │"
        lines.append(f"{tag}{''.join(row)}│")
    lines.append(f"   └{'─' * width}┘")
    lines.append(f"     0.0s (起跳)      t_apex={t_apex:.2f}s (最高点)      t_total={t_total:.2f}s (落地)")
    lines.append("     图例: ▲ 上升段(从容瞄准) | ★ 顶点微滞空 | ▼ 非对称干脆下落(速度加快)")
    return "\n".join(lines)


def generate_unity_csharp(k_vert: dict, k_horiz: dict, t: dict) -> str:
    return f"""// ============================================================================
// Nintendo-Style Mario Kinematics Controller (Unity C#)
// Generated by game_feel_calculator.py
// ============================================================================
using UnityEngine;

[RequireComponent(typeof(CharacterController))]
public class MarioKinematicsController : MonoBehaviour
{{
    [Header("Horizontal Kinematics (Run & Skid)")]
    public float maxSpeed = {k_horiz['max_speed']:.2f}f;
    public float acceleration = {k_horiz['acceleration']:.2f}f;
    public float skidDeceleration = {k_horiz['skid_deceleration']:.2f}f;
    public float airControl = {k_horiz['air_control']:.2f}f;

    [Header("Jump Parameters (Calculated)")]
    public float jumpHeight = {k_vert['height']:.2f}f;
    public float timeToApex = {k_vert['apex_time']:.2f}f;
    public float fallMultiplier = {k_vert['fall_multiplier']:.2f}f;

    [Header("Runtime Physics (Read Only)")]
    [SerializeField] private float jumpVelocity = {k_vert['jump_velocity']:.2f}f;
    [SerializeField] private float gravityUp = {k_vert['gravity_up']:.2f}f;
    [SerializeField] private float gravityDown = {k_vert['gravity_down']:.2f}f;
    [SerializeField] private float terminalVelocity = {k_vert['terminal_velocity']:.2f}f;

    [Header("Grace & Ergonomics")]
    public float coyoteTime = {t['coyote_time_ms'] / 1000.0:.3f}f; // {t['coyote_time_frames']} frames @{t['fps']}fps
    public float inputBufferTime = {t['input_buffer_ms'] / 1000.0:.3f}f; // {t['input_buffer_frames']} frames @{t['fps']}fps

    private float _coyoteTimer;
    private float _bufferTimer;
    private Vector3 _velocity;
    private CharacterController _controller;

    private void Awake()
    {{
        _controller = GetComponent<CharacterController>();
        // 动态确保物理一致性
        gravityUp = (2f * jumpHeight) / Mathf.Pow(timeToApex, 2);
        jumpVelocity = (2f * jumpHeight) / timeToApex;
        gravityDown = gravityUp * fallMultiplier;
    }}

    private void Update()
    {{
        bool isGrounded = _controller.isGrounded;
        float inputX = Input.GetAxisRaw("Horizontal");

        // 1. 水平运动与急刹处理 (Horizontal Kinematics)
        float targetSpeed = inputX * maxSpeed;
        float currentAcc = isGrounded ? acceleration : (acceleration * airControl);
        
        // 检测急刹 (当前速度与输入方向相反)
        if (isGrounded && inputX != 0 && Mathf.Sign(inputX) != Mathf.Sign(_velocity.x) && Mathf.Abs(_velocity.x) > 0.5f)
        {{
            currentAcc = skidDeceleration; // 触发急刹减速
        }}
        _velocity.x = Mathf.MoveTowards(_velocity.x, targetSpeed, currentAcc * Time.deltaTime);

        // 2. 土狼时间与输入缓冲 (Grace Timers)
        if (isGrounded)
        {{
            _coyoteTimer = coyoteTime;
            if (_velocity.y < 0) _velocity.y = -2f; // 贴地吸附
        }}
        else
        {{
            _coyoteTimer -= Time.deltaTime;
        }}

        if (Input.GetButtonDown("Jump"))
        {{
            _bufferTimer = inputBufferTime;
        }}
        else
        {{
            _bufferTimer -= Time.deltaTime;
        }}

        // 3. 触发跳跃: 拥有缓冲 且 在土狼时间内
        if (_bufferTimer > 0f && _coyoteTimer > 0f)
        {{
            _velocity.y = jumpVelocity;
            _bufferTimer = 0f;
            _coyoteTimer = 0f;
        }}

        // 4. 非对称垂直重力应用 (长按大跳与短按小跳截断)
        if (_velocity.y > 0)
        {{
            // 上升阶段: 松开跳跃键提前施加下落重力截断
            float currentGravity = Input.GetButton("Jump") ? gravityUp : gravityDown;
            _velocity.y -= currentGravity * Time.deltaTime;
        }}
        else
        {{
            // 下落阶段: 始终施加干脆迅猛的下落重力
            _velocity.y -= gravityDown * Time.deltaTime;
            _velocity.y = Mathf.Max(_velocity.y, -terminalVelocity);
        }}

        _controller.Move(_velocity * Time.deltaTime);
    }}
}}
"""


def generate_godot_gdscript(k_vert: dict, k_horiz: dict, t: dict) -> str:
    return f"""# ============================================================================
# Nintendo-Style Mario Kinematics Controller (Godot 4 GDScript)
# Generated by game_feel_calculator.py
# ============================================================================
extends CharacterBody2D

@export_group("Horizontal Kinematics")
@export var max_speed: float = {k_horiz['max_speed'] * 50.0:.1f} # 像素/秒
@export var acceleration: float = {k_horiz['acceleration'] * 50.0:.1f}
@export var skid_deceleration: float = {k_horiz['skid_deceleration'] * 50.0:.1f}
@export var air_control: float = {k_horiz['air_control']:.2f}

@export_group("Jump Kinematics")
@export var jump_height: float = {k_vert['height'] * 50.0:.1f} # 像素高度
@export var time_to_apex: float = {k_vert['apex_time']:.2f}
@export var fall_multiplier: float = {k_vert['fall_multiplier']:.2f}

@export_group("Grace & Ergonomics")
@export var coyote_time: float = {t['coyote_time_ms'] / 1000.0:.3f} # {t['coyote_time_frames']} frames
@export var input_buffer_time: float = {t['input_buffer_ms'] / 1000.0:.3f} # {t['input_buffer_frames']} frames

var jump_velocity: float
var gravity_up: float
var gravity_down: float
var terminal_velocity: float

var coyote_timer: float = 0.0
var buffer_timer: float = 0.0

func _ready() -> void:
    gravity_up = (2.0 * jump_height) / pow(time_to_apex, 2)
    jump_velocity = -((2.0 * jump_height) / time_to_apex) # Godot Y轴向下为正
    gravity_down = gravity_up * fall_multiplier
    terminal_velocity = {k_vert['terminal_velocity'] * 50.0:.1f}

func _physics_process(delta: float) -> void:
    var input_x := Input.get_axis("ui_left", "ui_right")

    # 水平运动与急刹
    var target_speed := input_x * max_speed
    var current_acc := acceleration if is_on_floor() else (acceleration * air_control)
    if is_on_floor() and input_x != 0 and sign(input_x) != sign(velocity.x) and abs(velocity.x) > 10.0:
        current_acc = skid_deceleration
    velocity.x = move_toward(velocity.x, target_speed, current_acc * delta)

    # 容错缓冲
    if is_on_floor():
        coyote_timer = coyote_time
    else:
        coyote_timer -= delta

    if Input.is_action_just_pressed("ui_accept"):
        buffer_timer = input_buffer_time
    else:
        buffer_timer -= delta

    # 跳跃触发
    if buffer_timer > 0.0 and coyote_timer > 0.0:
        velocity.y = jump_velocity
        buffer_timer = 0.0
        coyote_timer = 0.0

    # 非对称重力处理
    if velocity.y < 0:
        var g = gravity_up if Input.is_action_pressed("ui_accept") else gravity_down
        velocity.y += g * delta
    else:
        velocity.y += gravity_down * delta
        velocity.y = min(velocity.y, terminal_velocity)

    move_and_slide()
"""


def generate_unreal_cpp(k_vert: dict, k_horiz: dict, t: dict) -> str:
    return f"""// ============================================================================
// Nintendo-Style Mario Kinematics Configuration (Unreal Engine 5 C++ & CMC)
// Generated by game_feel_calculator.py
// ============================================================================
// 在 ACharacter 派生类的构造函数或 BeginPlay 中配置 UCharacterMovementComponent (CMC):

void AMarioCharacter::SetupNintendoKinematics()
{{
    UCharacterMovementComponent* CMC = GetCharacterMovement();
    if (!CMC) return;

    // 1. 水平奔跑与急刹摩擦力 (CMC Parameters in cm/s)
    CMC->MaxWalkSpeed = {k_horiz['max_speed'] * 100.0:.1f}f;                 // 最大跑速 ({k_horiz['max_speed']:.2f} m/s)
    CMC->MaxAcceleration = {k_horiz['acceleration'] * 100.0:.1f}f;             // 起步加速度 ({k_horiz['acceleration']:.2f} m/s²)
    CMC->BrakingDecelerationWalking = {k_horiz['skid_deceleration'] * 100.0:.1f}f; // 急刹减速度 ({k_horiz['skid_deceleration']:.2f} m/s²)
    CMC->GroundFriction = 8.0f;                                     // 地面摩擦系数 (干脆起步与刹停)
    CMC->AirControl = {k_horiz['air_control']:.2f}f;                                    // 空中操控度 (保留起跳惯性但可微调)

    // 2. 垂直起跳与非对称重力 (Unreal Z-Axis in cm/s)
    CMC->JumpZVelocity = {k_vert['jump_velocity'] * 100.0:.1f}f;              // 初速度 ({k_vert['jump_velocity']:.2f} m/s -> {k_vert['height']:.2f}m 高度)
    
    // Unreal 默认重力为 980 cm/s² (9.8 m/s²), 计算重力比例:
    const float UnrealBaseGravity = 980.0f;
    const float DesiredUpGravity = {k_vert['gravity_up'] * 100.0:.1f}f;
    const float DesiredDownGravity = {k_vert['gravity_down'] * 100.0:.1f}f;

    CMC->GravityScale = DesiredUpGravity / UnrealBaseGravity;       // 上升基准重力倍率: {k_vert['gravity_up'] / 9.8:.2f}x
    
    // 3. 隐性输入容错与非对称 Tick 动态调节 (在 Tick 中根据下落状态动态调节 GravityScale):
    // if (CMC->Velocity.Z < 0.0f || !bIsJumpHeld)
    // {{
    //     CMC->GravityScale = {k_vert['gravity_down'] / 9.8:.2f}f; // 下落与小跳松键时快速下坠 ({k_vert['fall_multiplier']:.1f}x)
    // }}
    // else
    // {{
    //     CMC->GravityScale = {k_vert['gravity_up'] / 9.8:.2f}f;   // 正常上升重力
    // }}

    // 4. 土狼时间与输入缓冲配置 (毫秒与帧数):
    // CoyoteTime: {t['coyote_time_ms']:.1f} ms ({t['coyote_time_frames']} 帧 @{t['fps']}fps)
    // InputBufferTime: {t['input_buffer_ms']:.1f} ms ({t['input_buffer_frames']} 帧 @{t['fps']}fps)
}}
"""


def generate_yaml_payload(k_vert: dict, k_horiz: dict, t: dict, verb_name: str = "Mario Run & Jump") -> str:
    """输出符合 PIPELINE_ROUTING 标准契约的 ToyAndKinematics YAML Payload"""
    return f"""payload_type: ToyAndKinematics
version: "1.1"
toy_verb: "{verb_name}"
multi_solution_matrix:
  movement: "水平惯性加速、急刹变向与非对称重力跳跃"
  combat: "踏踩敌人跳跃借力、下落重力强化砸地冲击"
  puzzle: "小跳与大跳高度差越过低空尖刺，急刹避开突然出现的陷阱"
kinematics_parameters:
  horizontal:
    max_speed_mps: {k_horiz['max_speed']:.2f}
    acceleration_mps2: {k_horiz['acceleration']:.2f}
    skid_deceleration_mps2: {k_horiz['skid_deceleration']:.2f}
    skid_distance_m: {k_horiz['skid_distance']:.3f}
    air_control_factor: {k_horiz['air_control']:.2f}
  vertical:
    jump_height_m: {k_vert['height']:.2f}
    time_to_apex_s: {k_vert['apex_time']:.2f}
    fall_multiplier: {k_vert['fall_multiplier']:.2f}
    jump_velocity_mps: {k_vert['jump_velocity']:.2f}
    gravity_up_mps2: {k_vert['gravity_up']:.2f}
    gravity_down_mps2: {k_vert['gravity_down']:.2f}
    total_air_time_s: {k_vert['total_air_time']:.3f}
  grace_and_juice:
    coyote_time_ms: {t['coyote_time_ms']:.1f}
    input_buffer_ms: {t['input_buffer_ms']:.1f}
    hitstop_light_frames: {t['light_hitstop_frames']}
    hitstop_heavy_frames: {t['heavy_hitstop_frames']}
    screen_shake_frames: {t['screen_shake_frames']}
"""


def main():
    parser = argparse.ArgumentParser(description="Nintendo Game Feel & Kinematics Calculator")
    parser.add_argument("--height", "-H", type=float, default=3.5, help="目标跳跃高度 (米/格，默认 3.5)")
    parser.add_argument("--apex_time", "-T", type=float, default=0.38, help="到达最高点时间 (秒，默认 0.38)")
    parser.add_argument("--fall_multiplier", "-F", type=float, default=1.8, help="下落重力倍率 (默认 1.8x)")
    parser.add_argument("--speed", "-S", type=float, default=8.0, help="最大奔跑速度 (m/s，默认 8.0)")
    parser.add_argument("--acc_time", type=float, default=0.15, help="起步加速至满速时间 (秒，默认 0.15)")
    parser.add_argument("--skid_time", type=float, default=0.12, help="反向急刹至停稳时间 (秒，默认 0.12)")
    parser.add_argument("--air_control", type=float, default=0.65, help="空中操控阻尼因子 (默认 0.65)")
    parser.add_argument("--fps", type=int, default=60, help="基准目标帧率 (默认 60fps)")
    parser.add_argument("--toy-verb", "--toy_verb", type=str, default="Mario Standard Jump & Skid", help="核心玩具动词名称")

    # 双向契约管道输入
    parser.add_argument("--from-payload", "--from_payload", "-i", type=str, help="从文件路径、原始字符串或 stdin ('-') 载入上游标准契约 YAML/JSON 载荷")

    parser.add_argument("--render-ascii", action="store_true", help="在终端绘制 ASCII 跳跃轨迹曲线")
    parser.add_argument("--export-code", "--export_code", choices=["unity", "godot", "unreal", "none"], default="none", help="生成开箱即用代码")
    parser.add_argument("--export-payload", "--export-yaml", "--export_yaml", action="store_true", help="生成标准 Pipeline YAML 数据交换契约")
    parser.add_argument("--export-json", "--export_json", action="store_true", help="生成 JSON 结构化数据")

    args = parser.parse_args()

    # 处理双向管道输入
    if args.from_payload:
        loaded = parse_payload_data(args.from_payload)
        if loaded:
            p_type = loaded.get("payload_type", "Unknown")
            print(f"📥 成功载入上游契约载荷 [{p_type}]")
            if "toy_verb" in loaded:
                args.toy_verb = str(loaded["toy_verb"])
            elif "high_concept" in loaded:
                args.toy_verb = str(loaded["high_concept"])

            kp = loaded.get("kinematics_parameters", {})
            if "jump_height" in kp:
                args.height = float(kp["jump_height"])
            if "time_to_apex" in kp:
                args.apex_time = float(kp["time_to_apex"])
            if "fall_multiplier" in kp:
                args.fall_multiplier = float(kp["fall_multiplier"])
            if "max_speed" in kp:
                args.speed = float(kp["max_speed"])
            elif "speed" in kp:
                args.speed = float(kp["speed"])

    k_vert = solve_jump_kinematics(args.height, args.apex_time, args.fall_multiplier)
    k_horiz = solve_horizontal_kinematics(args.speed, args.acc_time, args.skid_time, args.air_control)
    t = calculate_tolerances(args.fps)

    if args.export_payload:
        print(generate_yaml_payload(k_vert, k_horiz, t, args.toy_verb))
        return

    if args.export_json:
        export_dict = {
            "toy_verb": args.toy_verb,
            "vertical_kinematics": k_vert,
            "horizontal_kinematics": k_horiz,
            "tolerances": t
        }
        print(json.dumps(export_dict, indent=2, ensure_ascii=False))
        return

    print("=" * 76)
    print("🍄 任天堂手感动力学计算报告 (Nintendo Kinematics & Game Feel Report)")
    print("=" * 76)
    print(f"🎯 核心动词: 【{args.toy_verb}】")
    print(f"🎯 基础输入: 跳跃高度 = {k_vert['height']:.2f}m | 上升顶点时间 = {k_vert['apex_time']:.2f}s | 下落倍率 = {k_vert['fall_multiplier']:.2f}x | 跑速 = {k_horiz['max_speed']:.2f}m/s")
    print("-" * 76)
    print("📐 1. 垂直跳跃动力学 (Vertical Kinematics):")
    print(f"   • 起跳初速度 (V0)            : {k_vert['jump_velocity']:.2f} m/s")
    print(f"   • 上升重力加速度 (g_up)       : {k_vert['gravity_up']:.2f} m/s²")
    print(f"   • 下落重力加速度 (g_down)     : {k_vert['gravity_down']:.2f} m/s² ({k_vert['fall_multiplier']:.1f}x 上升重力)")
    print(f"   • 下落持续时间 (t_fall)       : {k_vert['fall_time']:.3f} s (比上升快 {(1 - k_vert['fall_time']/k_vert['apex_time'])*100:.1f}%)")
    print(f"   • 总滞空时间 (t_air)          : {k_vert['total_air_time']:.3f} s")
    print(f"   • 触地瞬时速度 (V_impact)     : {k_vert['impact_velocity']:.2f} m/s")
    print(f"   • 建议终端限速 (V_terminal)   : {k_vert['terminal_velocity']:.2f} m/s")
    print("-" * 76)
    print("🏃 2. 水平奔跑与急刹动力学 (Horizontal Kinematics & Skid):")
    print(f"   • 起步加速度 (a_run)          : {k_horiz['acceleration']:.2f} m/s² (0 到满速耗时 {k_horiz['time_to_max']:.2f}s)")
    print(f"   • 急刹减速度 (a_skid)         : {k_horiz['skid_deceleration']:.2f} m/s² (反向打杆急刹耗时 {k_horiz['skid_time']:.2f}s)")
    print(f"   • 急刹滑行距离 (S_skid)       : {k_horiz['skid_distance']:.3f} m (用于规划平台边缘安全边距)")
    print(f"   • 自然松键滑行距离 (S_friction): {k_horiz['friction_stop_distance']:.3f} m (耗时 {k_horiz['friction_stop_time']:.2f}s)")
    print(f"   • 空中转向阻尼 (Air Control)  : {k_horiz['air_control']:.2f} (保留惯性同时允许空中微调)")
    print("-" * 76)
    print(f"✨ 3. 隐性容错与打击感毫秒/帧数换算 (@ {t['fps']} FPS):")
    print(f"   • 土狼时间 (Coyote Time)      : {t['coyote_time_ms']:.1f} ms  👉  {t['coyote_time_frames']} 帧")
    print(f"   • 预输入缓冲 (Input Buffer)   : {t['input_buffer_ms']:.1f} ms  👉  {t['input_buffer_frames']} 帧")
    print(f"   • 轻攻击卡肉顿挫 (Hitstop)    : {t['light_hitstop_frames']} 帧  👉  {t['light_hitstop_ms']:.1f} ms")
    print(f"   • 重击/处决卡肉顿挫           : {t['heavy_hitstop_frames']} 帧  👉  {t['heavy_hitstop_ms']:.1f} ms")
    print(f"   • 攻击命中微震 (Screen Shake) : {t['screen_shake_frames']} 帧  👉  {t['screen_shake_ms']:.1f} ms")
    print(f"   • 边缘直角滑入 (Corner Slip)  : {t['corner_slip_pixels']} px 自动平移修正")
    print("=" * 76)

    if args.render_ascii:
        print("\n📈 跳跃非对称轨迹图 (Mario Asymmetric Jump Arc Visualizer):")
        print(render_ascii_jump_trajectory(k_vert, k_horiz))

    if args.export_code == "unity":
        print("\n" + generate_unity_csharp(k_vert, k_horiz, t))
    elif args.export_code == "godot":
        print("\n" + generate_godot_gdscript(k_vert, k_horiz, t))
    elif args.export_code == "unreal":
        print("\n" + generate_unreal_cpp(k_vert, k_horiz, t))


if __name__ == "__main__":
    main()

