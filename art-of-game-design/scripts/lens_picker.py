#!/usr/bin/env python3
"""
The Art of Game Design: 113 Lenses Picker & Diagnostic CLI Tool
基于 Jesse Schell《游戏设计的艺术：透镜之书》113 全景透镜的标准数据库、智能检索、靶向推荐与导出工具。

Usage:
    python lens_picker.py --random 3
    python lens_picker.py --tag combat
    python lens_picker.py --tag pacing --export-md
    python lens_picker.py --id 1 8 31 --export-yaml
    python lens_picker.py --query "好奇心"
    python lens_picker.py --category "挑战与心流"
"""

import argparse
import json
import os
import random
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


# 113 全景透镜完整数据库 (严格 1 ~ 113 连续无遗漏)
LENSES_DB: List[Dict[str, Any]] = [
    # 一、 基础体验、主题与终极问题 (#1 ~ #10)
    {
        "id": 1,
        "name_en": "Lens of Essential Experience",
        "name_cn": "基础体验透镜",
        "category": "基础体验与终极问题",
        "tags": ["core", "experience", "onboarding", "pitch"],
        "questions": [
            "我希望玩家获得的本质体验是什么？",
            "这种体验的核心情感与生理感受是什么？",
            "游戏的机制、故事、美学和技术如何促成这种体验？"
        ]
    },
    {
        "id": 2,
        "name_en": "Lens of Surprise",
        "name_cn": "惊喜透镜",
        "category": "基础体验与终极问题",
        "tags": ["emotion", "pacing", "juice", "story"],
        "questions": [
            "玩家在游玩时会因什么而感到惊喜？",
            "故事中是否有令人意外的转折？机制中是否有意想不到的规则？",
            "我们的规则是让事情变得完全可预测，还是能孕育出戏剧性？"
        ]
    },
    {
        "id": 3,
        "name_en": "Lens of Fun",
        "name_cn": "乐趣透镜",
        "category": "基础体验与终极问题",
        "tags": ["core", "gameplay", "motivation", "audit"],
        "questions": [
            "游戏中究竟哪一部分让玩家感到纯粹的好玩？",
            "哪些环节成了枯燥的打工（Chore）而非享受？",
            "如何放大好玩的局部，砍掉拖沓的非必要环节？"
        ]
    },
    {
        "id": 4,
        "name_en": "Lens of Curiosity",
        "name_cn": "好奇心透镜",
        "category": "基础体验与终极问题",
        "tags": ["exploration", "puzzle", "level", "motivation"],
        "questions": [
            "游戏在玩家心中种下了哪些真实的疑问？",
            "我是否在恰当的时机抛出线索，让玩家迫不及待想去探索？"
        ]
    },
    {
        "id": 5,
        "name_en": "Lens of Endogenous Value",
        "name_cn": "内在价值透镜",
        "category": "基础体验与终极问题",
        "tags": ["economy", "reward", "motivation"],
        "questions": [
            "游戏中的物品、货币、声望对玩家来说真正有价值吗？",
            "这种价值是如何通过稀缺性、实用性或情感寄托建立起来的？"
        ]
    },
    {
        "id": 6,
        "name_en": "Lens of the Problem Statement",
        "name_cn": "终极问题透镜",
        "category": "基础体验与终极问题",
        "tags": ["core", "pitch", "audit"],
        "questions": [
            "我们究竟在试图解决什么问题？",
            "我们当前的方案是否真的切中了核心问题，还是在解决无关副产物？"
        ]
    },
    {
        "id": 7,
        "name_en": "Lens of the Elemental Tetrad",
        "name_cn": "基础四元组透镜",
        "category": "基础体验与终极问题",
        "tags": ["tetrad", "system", "balance", "core"],
        "questions": [
            "机制、故事、美学、技术四大元素是否处于均衡支撑状态？",
            "改变其中一个元素时，是否对其他三个元素进行了合理的补偿？"
        ]
    },
    {
        "id": 8,
        "name_en": "Lens of the Unifying Theme",
        "name_cn": "统一主题透镜",
        "category": "基础体验与终极问题",
        "tags": ["theme", "story", "aesthetics", "core"],
        "questions": [
            "游戏的核心主题用一句话怎么表达？",
            "所有的机制与细节是在强化这个主题，还是在分散主题的感染力？"
        ]
    },
    {
        "id": 9,
        "name_en": "Lens of Holographic Design",
        "name_cn": "全息设计透镜",
        "category": "基础体验与终极问题",
        "tags": ["theme", "polish", "aesthetics", "core"],
        "questions": [
            "如果把游戏的某一个孤立局部单独拿出来，它是否体现了整体的灵魂与设计风格？"
        ]
    },
    {
        "id": 10,
        "name_en": "Lens of Listening",
        "name_cn": "倾听透镜",
        "category": "基础体验与终极问题",
        "tags": ["playtesting", "team", "audit"],
        "questions": [
            "我是否真正倾听了团队成员的顾虑？",
            "我是否倾听了玩家测试时的真实身体语言？",
            "我是否倾听了游戏原型自发产生的进化方向？"
        ]
    },

    # 二、 玩家心理、乐趣与动机 (#11 ~ #20)
    {
        "id": 11,
        "name_en": "Lens of Infinite Inspiration",
        "name_cn": "无限灵感透镜",
        "category": "玩家心理与动机",
        "tags": ["ideation", "creativity"],
        "questions": [
            "我能否从非游戏领域（建筑、戏剧、烹饪、自然界）汲取设计灵感？",
            "如何把现实生活中的某种微妙体验转化为游戏机制？"
        ]
    },
    {
        "id": 12,
        "name_en": "Lens of Transformation",
        "name_cn": "转化透镜",
        "category": "玩家心理与动机",
        "tags": ["transformation", "growth", "experience"],
        "questions": [
            "这款游戏在何种程度上改变了玩家（知识、技能、心境、世界观）？",
            "玩家在离开游戏后，是否获得了正向的情感沉淀或心智提升？"
        ]
    },
    {
        "id": 13,
        "name_en": "Lens of Creativity",
        "name_cn": "创造力透镜",
        "category": "玩家心理与动机",
        "tags": ["creativity", "agency", "sandbox"],
        "questions": [
            "游戏给玩家留下了多大的创造空间（建造、配装、策略自由度）？",
            "玩家的创造物能否在游戏世界中获得有意义的反馈与展示？"
        ]
    },
    {
        "id": 14,
        "name_en": "Lens of Cognitive Load",
        "name_cn": "认知负荷透镜",
        "category": "玩家心理与动机",
        "tags": ["ui", "onboarding", "accessibility", "combat"],
        "questions": [
            "玩家在同一瞬间需要记住并处理多少个信息项？",
            "短期工作记忆是否超载？是否有更优雅的信息分组与直觉化表达？"
        ]
    },
    {
        "id": 15,
        "name_en": "Lens of Emotion",
        "name_cn": "情感透镜",
        "category": "玩家心理与动机",
        "tags": ["emotion", "story", "aesthetics"],
        "questions": [
            "我希望玩家在体验的这一刻感受到什么情绪（敬畏、恐惧、温馨、解脱）？",
            "是什么触发了这种情绪？是美学、音乐还是机制带来的紧张感？"
        ]
    },
    {
        "id": 16,
        "name_en": "Lens of Wish Fulfillment",
        "name_cn": "愿望满足透镜",
        "category": "玩家心理与动机",
        "tags": ["fantasy", "motivation", "experience"],
        "questions": [
            "这个游戏帮助玩家达成了现实中无法实现的何种梦想（飞翔、主宰命运、拥有伙伴）？",
            "游戏的包装与反馈是否让这种梦想感足够逼真与畅快？"
        ]
    },
    {
        "id": 17,
        "name_en": "Lens of Imagination",
        "name_cn": "想象力透镜",
        "category": "玩家心理与动机",
        "tags": ["imagination", "world", "story"],
        "questions": [
            "游戏留白了哪些部分让玩家的想象力去填补？",
            "过多的细节展示是否反而扼杀了玩家脑补的乐趣？"
        ]
    },
    {
        "id": 18,
        "name_en": "Lens of Immersion",
        "name_cn": "沉浸感透镜",
        "category": "玩家心理与动机",
        "tags": ["immersion", "ui", "aesthetics", "world"],
        "questions": [
            "是什么打破了玩家的沉浸感（刺眼的 UI、穿模、生硬的加载）？",
            "如何让玩家完全忘记现实世界的存在？"
        ]
    },
    {
        "id": 19,
        "name_en": "Lens of Competence",
        "name_cn": "胜任感透镜",
        "category": "玩家心理与动机",
        "tags": ["mastery", "progression", "combat", "motivation"],
        "questions": [
            "玩家在什么时候感觉自己变强大了、变聪明了？",
            "游戏是否提供了清晰的能力验证舞台，让玩家享受掌控感的成就？"
        ]
    },
    {
        "id": 20,
        "name_en": "Lens of Autonomy",
        "name_cn": "自主权透镜",
        "category": "玩家心理与动机",
        "tags": ["agency", "level", "exploration"],
        "questions": [
            "玩家是否感觉自己拥有真正的选择自由？",
            "游戏的引导是否过于专横（Railroading）以至于剥夺了玩家的主动权？"
        ]
    },

    # 三、 机制、规则与状态空间 (#21 ~ #30)
    {
        "id": 21,
        "name_en": "Lens of Space",
        "name_cn": "空间透镜",
        "category": "机制与规则",
        "tags": ["level", "space", "combat", "topology"],
        "questions": [
            "游戏的空间维度与边界是什么？",
            "空间的几何拓扑如何塑造了玩家的移动路径与战术选择？"
        ]
    },
    {
        "id": 22,
        "name_en": "Lens of Time",
        "name_cn": "时间透镜",
        "category": "机制与规则",
        "tags": ["pacing", "tension", "combat"],
        "questions": [
            "游戏中的时间是连续的、回合制的还是动态流逝的？",
            "时间压力是如何驱动玩家情绪张力的？是否有冗长无聊的垃圾时间？"
        ]
    },
    {
        "id": 23,
        "name_en": "Lens of Objects and Attributes",
        "name_cn": "对象与属性透镜",
        "category": "机制与规则",
        "tags": ["system", "mechanics", "data"],
        "questions": [
            "游戏世界中有哪些核心实体对象？",
            "这些对象拥有哪些公开或隐藏的属性？属性的变化如何驱动状态机流转？"
        ]
    },
    {
        "id": 24,
        "name_en": "Lens of Actions",
        "name_cn": "动作透镜",
        "category": "机制与规则",
        "tags": ["verbs", "combat", "mechanics", "gameplay"],
        "questions": [
            "玩家拥有的基础动作动词是什么？",
            "基础动作之间能否产生复合动作或涌现出意想不到的操作连招？"
        ]
    },
    {
        "id": 25,
        "name_en": "Lens of Rules",
        "name_cn": "规则透镜",
        "category": "机制与规则",
        "tags": ["rules", "balance", "clarity"],
        "questions": [
            "基础规则与操作规则是否清晰明了？",
            "底层法则是否自洽，有没有模糊不清引发争议的灰色地带？"
        ]
    },
    {
        "id": 26,
        "name_en": "Lens of Skill",
        "name_cn": "技巧透镜",
        "category": "机制与规则",
        "tags": ["skill", "balance", "combat", "mastery"],
        "questions": [
            "游戏需要玩家付出何种类型的技巧（反应、心理博弈、战术规划、记忆）？",
            "技巧的上限是否足够高，能让硬核玩家持续钻研？"
        ]
    },
    {
        "id": 27,
        "name_en": "Lens of Chance",
        "name_cn": "偶然性与运气透镜",
        "category": "机制与规则",
        "tags": ["random", "balance", "roguelike", "dice"],
        "questions": [
            "游戏中引入了哪些随机要素？",
            "随机性是用于增加不确定性的乐趣与风险博弈，还是导致挫败的根源？"
        ]
    },
    {
        "id": 28,
        "name_en": "Lens of State Space",
        "name_cn": "状态空间透镜",
        "category": "机制与规则",
        "tags": ["system", "balance", "state-space"],
        "questions": [
            "游戏可能产生的所有状态总数有多大？",
            "状态空间是否足够广阔以支撑重玩价值，又不会过于庞大导致系统无法收敛？"
        ]
    },
    {
        "id": 29,
        "name_en": "Lens of Emergence",
        "name_cn": "涌现规则透镜",
        "category": "机制与规则",
        "tags": ["system", "emergence", "sandbox", "multi-solution"],
        "questions": [
            "简单的底层规则是否能组合出复杂、精彩、不可预知的宏观游戏局面？"
        ]
    },
    {
        "id": 30,
        "name_en": "Lens of Dynamic Systems",
        "name_cn": "动态系统透镜",
        "category": "机制与规则",
        "tags": ["system", "feedback", "economy", "balance"],
        "questions": [
            "系统的正反馈（滚雪球）与负反馈（自我平衡）回路如何交互？",
            "系统在极限状态下会不会崩溃或陷入死锁循环？"
        ]
    },

    # 四、 挑战、心流与技能成长 (#31 ~ #40)
    {
        "id": 31,
        "name_en": "Lens of Flow",
        "name_cn": "心流透镜",
        "category": "挑战与心流",
        "tags": ["flow", "balance", "pacing", "challenge"],
        "questions": [
            "挑战的难度与玩家当前的技能水平是否精确匹配？",
            "玩家处于心流通道中，还是掉入了“焦虑区”或“厌倦区”？",
            "目标是否明确？反馈是否即时清晰？"
        ]
    },
    {
        "id": 32,
        "name_en": "Lens of Challenge",
        "name_cn": "挑战阶梯透镜",
        "category": "挑战与心流",
        "tags": ["challenge", "progression", "level", "pacing"],
        "questions": [
            "挑战是否保持了渐进的阶梯式提升？",
            "在面对大挑战前，玩家是否获得了足够的练习与小胜激励？"
        ]
    },
    {
        "id": 33,
        "name_en": "Lens of Punishment",
        "name_cn": "惩罚透镜",
        "category": "挑战与心流",
        "tags": ["punishment", "balance", "risk-reward"],
        "questions": [
            "惩罚的严厉程度是否与犯错成本相称？",
            "惩罚是否在教导玩家进步，还是在无意义地消耗玩家时间？"
        ]
    },
    {
        "id": 34,
        "name_en": "Lens of Reward",
        "name_cn": "奖励透镜",
        "category": "挑战与心流",
        "tags": ["reward", "economy", "motivation"],
        "questions": [
            "玩家获得了哪些维度的奖励（代币、能力、新剧情、审美享受）？",
            "奖励的发放节奏是否遵循了变动比率强化时刻？"
        ]
    },
    {
        "id": 35,
        "name_en": "Lens of Meaningful Choices",
        "name_cn": "意义选择透镜",
        "category": "挑战与心流",
        "tags": ["agency", "balance", "combat", "strategy"],
        "questions": [
            "玩家面临的分支选择是否真正改变了后续局面？",
            "是否存在‘无脑最优解（Dominant Strategy）’让其他选项变成废品？"
        ]
    },
    {
        "id": 36,
        "name_en": "Lens of Triangularity",
        "name_cn": "三角形博弈透镜",
        "category": "挑战与心流",
        "tags": ["risk-reward", "balance", "combat"],
        "questions": [
            "是否存在‘低风险低回报’与‘高风险高回报’的经典三角形抉择？",
            "这种抉择是否促使玩家主动评估自身承受力并产生刺激感？"
        ]
    },
    {
        "id": 37,
        "name_en": "Lens of Grace",
        "name_cn": "隐性容错透镜",
        "category": "挑战与心流",
        "tags": ["game-feel", "juice", "coyote-time", "polish"],
        "questions": [
            "系统是否在底层对玩家的微小失误进行了宽容处理（土狼时间、缓冲、残血保护）？",
            "这种宽容是否保护了玩家的心流不被挫败感轻易打断？"
        ]
    },
    {
        "id": 38,
        "name_en": "Lens of Pacing",
        "name_cn": "节奏与节拍透镜",
        "category": "挑战与心流",
        "tags": ["pacing", "tension", "level", "flow"],
        "questions": [
            "紧张的高潮与放松的呼吸区是如何交替出现的？",
            "游戏是否陷入了一刻不停的疲劳轰炸或拖沓枯燥？"
        ]
    },
    {
        "id": 39,
        "name_en": "Lens of Practice",
        "name_cn": "练习与复盘透镜",
        "category": "挑战与心流",
        "tags": ["practice", "mastery", "flow"],
        "questions": [
            "游戏是否为玩家提供了安全练习复杂机制的机会？",
            "失败后，玩家能否清楚知道自己死在哪里并在脑海中迅速复盘？"
        ]
    },
    {
        "id": 40,
        "name_en": "Lens of Self-Expression",
        "name_cn": "自我表达透镜",
        "category": "挑战与心流",
        "tags": ["agency", "customization", "creativity"],
        "questions": [
            "不同玩家玩同一个关卡时，能否展现出截然不同的个人风格与打法？",
            "系统是否提供了足够的个性化表达空间？"
        ]
    },

    # 五、 谜题、控制与界面交互 (#41 ~ #50)
    {
        "id": 41,
        "name_en": "Lens of the Puzzle",
        "name_cn": "谜题透镜",
        "category": "谜题与交互",
        "tags": ["puzzle", "level", "aha-moment"],
        "questions": [
            "谜题的核心逻辑机制是否清晰？",
            "玩家在解开谜题时是否能体验到顿悟的‘Aha! Moment’快感？"
        ]
    },
    {
        "id": 42,
        "name_en": "Lens of Puzzle Accessibility",
        "name_cn": "谜题可读性透镜",
        "category": "谜题与交互",
        "tags": ["puzzle", "clarity", "onboarding"],
        "questions": [
            "玩家在动手前能否清楚理解谜题的目标与规则？",
            "谜题是否依赖不讲理的穷举尝试，还是依赖逻辑推理？"
        ]
    },
    {
        "id": 43,
        "name_en": "Lens of Indirect Control",
        "name_cn": "间接控制透镜",
        "category": "谜题与交互",
        "tags": ["guidance", "level", "invisible-tutorial", "lighting"],
        "questions": [
            "我如何通过光照、音效、构图和诱饵引导玩家，同时让他们觉得这是自己的决定？"
        ]
    },
    {
        "id": 44,
        "name_en": "Lens of Control",
        "name_cn": "控制感透镜",
        "category": "谜题与交互",
        "tags": ["game-feel", "input", "mechanics"],
        "questions": [
            "按键输入与屏幕角色的物理反应之间是否丝滑顺畅、毫无阻滞？",
            "玩家是否感觉角色化身就是自己身体的延伸？"
        ]
    },
    {
        "id": 45,
        "name_en": "Lens of the Interface",
        "name_cn": "界面透明度透镜",
        "category": "谜题与交互",
        "tags": ["ui", "ux", "immersion"],
        "questions": [
            "UI 界面是隐形无感地辅助玩家，还是笨重地阻挡在玩家与世界之间？",
            "核心状态信息是否能在不打断视线焦点的情况下被轻松捕捉？"
        ]
    },
    {
        "id": 46,
        "name_en": "Lens of Diegesis",
        "name_cn": "游戏内界面透镜",
        "category": "谜题与交互",
        "tags": ["ui", "diegetic", "immersion"],
        "questions": [
            "哪些 UI 元素可以直接融入游戏世界本身（如背部血条、全息弹药表）？",
            "融入世界是否增强了整体沉浸感？"
        ]
    },
    {
        "id": 47,
        "name_en": "Lens of Juiciness",
        "name_cn": "触觉反馈透镜",
        "category": "谜题与交互",
        "tags": ["juice", "game-feel", "vibration", "hitstop"],
        "questions": [
            "玩家的操作是否能得到夸张、丰满、愉悦的多重视听反馈（微震、粒子、卡肉、音效）？"
        ]
    },
    {
        "id": 48,
        "name_en": "Lens of Visual Attention",
        "name_cn": "视野与注意力透镜",
        "category": "谜题与交互",
        "tags": ["visual", "ui", "framing", "guidance"],
        "questions": [
            "在任何一个关键瞬间，玩家的视线焦点落在哪里？",
            "画面中是否有相互抢夺注意力的多余视觉噪点？"
        ]
    },
    {
        "id": 49,
        "name_en": "Lens of Modes",
        "name_cn": "模式切换透镜",
        "category": "谜题与交互",
        "tags": ["ui", "modes", "input"],
        "questions": [
            "游戏存在多少种不同的操作/玩法模式（菜单、探索、战斗）？",
            "模式切换是否流畅无缝？玩家是否会因模式混乱而误操作？"
        ]
    },
    {
        "id": 50,
        "name_en": "Lens of Accessibility",
        "name_cn": "可达性与包容度透镜",
        "category": "谜题与交互",
        "tags": ["accessibility", "ui", "ux"],
        "questions": [
            "色盲、听障或反应速度较慢的玩家能否无障碍体验游戏的核心乐趣？",
            "是否提供了灵活的无障碍辅助选项与按键映射？"
        ]
    },

    # 六、 社交、竞争与社区生态 (#51 ~ #62)
    {
        "id": 51,
        "name_en": "Lens of Competition",
        "name_cn": "竞争透镜",
        "category": "社交与竞争",
        "tags": ["social", "pvp", "balance", "competition"],
        "questions": [
            "竞争是否公平、透明、让输赢双方都心服口服？",
            "竞争的核心胜负手是技巧博弈、心理预判还是运气？"
        ]
    },
    {
        "id": 52,
        "name_en": "Lens of Cooperation",
        "name_cn": "合作透镜",
        "category": "社交与竞争",
        "tags": ["social", "coop", "multiplayer"],
        "questions": [
            "合作是否是通关的必然需求，还是仅仅各玩各的？",
            "队友之间是否有互补的角色分工与非对称信息传递？"
        ]
    },
    {
        "id": 53,
        "name_en": "Lens of Friendship",
        "name_cn": "友谊与社交纽带透镜",
        "category": "社交与竞争",
        "tags": ["social", "friendship", "emotion"],
        "questions": [
            "游戏是否为玩家创造了互相倾听、互相帮助、建立真实信任与友谊的温情契机？"
        ]
    },
    {
        "id": 54,
        "name_en": "Lens of Community",
        "name_cn": "社区透镜",
        "category": "社交与竞争",
        "tags": ["social", "community", "ecosystem"],
        "questions": [
            "玩家在游戏外是否有交流攻略、二次创作、分享高光时刻的肥沃社区土壤？",
            "游戏机制是否在鼓励或滋养这种社区文化？"
        ]
    },
    {
        "id": 55,
        "name_en": "Lens of Griefing & Toxicity Prevention",
        "name_cn": "恶意行为遏制透镜",
        "category": "社交与竞争",
        "tags": ["social", "moderation", "rules"],
        "questions": [
            "机制中是否存在可能被恶意玩家利用来破坏他人体验的漏洞？",
            "系统如何从规则底层消除‘损人不利己’的捣乱空间？"
        ]
    },
    {
        "id": 56,
        "name_en": "Lens of the Spectator",
        "name_cn": "观众与观赏性透镜",
        "category": "社交与竞争",
        "tags": ["spectator", "streaming", "visual"],
        "questions": [
            "不亲自操作的旁观者能否轻松看懂当前局面的胜负走向与精彩操作？",
            "游戏是否具备极强的直播与观赛娱乐性？"
        ]
    },
    {
        "id": 57,
        "name_en": "Lens of Judgment",
        "name_cn": "评判透镜",
        "category": "社交与竞争",
        "tags": ["judgment", "rules", "social"],
        "questions": [
            "玩家在游戏中的表现由谁来评判（程序代码、对手投票、裁判）？",
            "评判标准是否具备公信力与一致性？"
        ]
    },
    {
        "id": 58,
        "name_en": "Lens of Governance",
        "name_cn": "规则制定透镜",
        "category": "社交与竞争",
        "tags": ["governance", "social", "rules"],
        "questions": [
            "公会或多人团队中，权力是如何分配与流转的？",
            "当玩家之间产生纠纷时，是否有清晰的制度与仲裁手段？"
        ]
    },
    {
        "id": 59,
        "name_en": "Lens of Comp-Op",
        "name_cn": "合作竞争透镜",
        "category": "社交与竞争",
        "tags": ["social", "coop", "competition"],
        "questions": [
            "游戏中是否存在表面合作但暗中争夺个人最高利益的半合作机制？",
            "这种微妙的博弈是否制造了良性戏剧冲突？"
        ]
    },
    {
        "id": 60,
        "name_en": "Lens of Teamwork",
        "name_cn": "团队协作透镜",
        "category": "社交与竞争",
        "tags": ["teamwork", "coop", "social"],
        "questions": [
            "团队成功是否要求成员之间产生高度默契与步调一致？",
            "队伍中是否存在‘搭便车（Free-riding）’现象破坏团队积极性？"
        ]
    },
    {
        "id": 61,
        "name_en": "Lens of Trust",
        "name_cn": "信任透镜",
        "category": "社交与竞争",
        "tags": ["social", "trust", "psychology"],
        "questions": [
            "玩家之间建立信任需要付出何种代价与时间？",
            "背叛的收益与惩罚是否经过严密权衡？"
        ]
    },
    {
        "id": 62,
        "name_en": "Lens of Social Presence",
        "name_cn": "社会临场感透镜",
        "category": "社交与竞争",
        "tags": ["social", "presence", "avatar"],
        "questions": [
            "玩家在虚拟世界中能否真切感受到其他真实人类的存在与呼吸？",
            "互动肢体语言与表情系统是否足够生动？"
        ]
    },

    # 七、 世界构建、叙事与角色 (#63 ~ #75)
    {
        "id": 63,
        "name_en": "Lens of the Story Machine",
        "name_cn": "故事机器透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "narrative", "emergence"],
        "questions": [
            "系统是在强行灌输死板剧本，还是像‘故事生成器’让玩家在交互中自发产生传奇？"
        ]
    },
    {
        "id": 64,
        "name_en": "Lens of the Character Arc",
        "name_cn": "角色弧光透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "character", "narrative"],
        "questions": [
            "角色在经历一系列事件后，内心信念与处事方式发生了怎样的深刻转变？",
            "玩家的操作与抉择是否加速或推动了这种转变？"
        ]
    },
    {
        "id": 65,
        "name_en": "Lens of the Hero's Journey",
        "name_cn": "英雄之旅透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "myth", "narrative"],
        "questions": [
            "叙事结构是否契合经典的坎贝尔英雄旅程阶段（启程、考验、深渊、蜕变归来）？",
            "每个阶段的机制难度与情感张力是否高度共振？"
        ]
    },
    {
        "id": 66,
        "name_en": "Lens of Character",
        "name_cn": "角色特质透镜",
        "category": "世界构建与叙事",
        "tags": ["character", "story", "motivation"],
        "questions": [
            "角色拥有哪些不可替代的性格弱点、欲望与独特魅力？",
            "这些特质如何在对白、动作与技能中自然流露？"
        ]
    },
    {
        "id": 67,
        "name_en": "Lens of World Building",
        "name_cn": "世界构建透镜",
        "category": "世界构建与叙事",
        "tags": ["world", "lore", "immersion"],
        "questions": [
            "这个虚构世界的历史、生态、文化和法则是否自洽且令人信服？",
            "世界中是否留下了引人入胜的未解之谜与环境叙事碎片？"
        ]
    },
    {
        "id": 68,
        "name_en": "Lens of Narrative Tension",
        "name_cn": "叙事张力透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "pacing", "tension"],
        "questions": [
            "推动故事前进的核心悬念与戏剧危机是什么？",
            "叙事张力的高潮是否与游戏中最艰难的机制 Boss 战精确重合？"
        ]
    },
    {
        "id": 69,
        "name_en": "Lens of Simple Story",
        "name_cn": "简单叙事透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "clarity", "theme"],
        "questions": [
            "如果必须用一句话向从未接触过游戏的人讲清故事主线，那句话是什么？",
            "故事是否因为堆砌了过多生造词汇而变得臃肿不堪？"
        ]
    },
    {
        "id": 70,
        "name_en": "Lens of Story Branching",
        "name_cn": "故事分支透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "branching", "agency"],
        "questions": [
            "剧情分支是真正改变了世界走向，还是仅仅最终殊途同归的假象？",
            "分支内容的制作成本与玩家体验回报是否匹配？"
        ]
    },
    {
        "id": 71,
        "name_en": "Lens of Indirect Narrative",
        "name_cn": "间接叙事透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "environmental", "world"],
        "questions": [
            "世界中的道具描述、建筑废墟、壁画与尸体姿势在向玩家讲述什么无声故事？",
            "玩家能否通过拼凑线索自发还原历史真相？"
        ]
    },
    {
        "id": 72,
        "name_en": "Lens of Ludonarrative Harmony",
        "name_cn": "玩法叙事协同透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "mechanics", "tetrad", "harmony"],
        "questions": [
            "玩家在游玩时反复执行的机械操作（如杀敌搜刮），是否与其扮演角色的道德信念相冲突？",
            "机制与剧情是否在同向强化同一种情感共振？"
        ]
    },
    {
        "id": 73,
        "name_en": "Lens of Character Desire",
        "name_cn": "角色欲望透镜",
        "category": "世界构建与叙事",
        "tags": ["character", "motivation", "story"],
        "questions": [
            "主角与反派各自最渴望得到什么？",
            "这种深层渴望如何驱动了整部游戏的核心矛盾？"
        ]
    },
    {
        "id": 74,
        "name_en": "Lens of Emotional Resonance",
        "name_cn": "情感共鸣透镜",
        "category": "世界构建与叙事",
        "tags": ["emotion", "story", "resonance"],
        "questions": [
            "剧情中的关键悲喜时刻能否触及人类共通的普世情感？",
            "故事是否让玩家产生了真正的同理心与情感羁绊？"
        ]
    },
    {
        "id": 75,
        "name_en": "Lens of Unspoken Narrative",
        "name_cn": "叙事留白透镜",
        "category": "世界构建与叙事",
        "tags": ["story", "imagination", "subtle"],
        "questions": [
            "故事中有哪些悬而未决的谜团故意没有给出标准答案？",
            "这种留白是否给玩家留下了持久的讨论与遐想空间？"
        ]
    },

    # 八、 美学、感觉与沉浸感知 (#76 ~ #85)
    {
        "id": 76,
        "name_en": "Lens of Style and Tone",
        "name_cn": "风格与语调透镜",
        "category": "美学与感知",
        "tags": ["aesthetics", "style", "art"],
        "questions": [
            "视觉与听觉风格（像素、赛博朋克、水墨、吉卜力风）是否与故事和机制完美契合？",
            "是否存在破坏风格一致性的突兀元素？"
        ]
    },
    {
        "id": 77,
        "name_en": "Lens of Atmosphere",
        "name_cn": "氛围透镜",
        "category": "美学与感知",
        "tags": ["atmosphere", "aesthetics", "immersion"],
        "questions": [
            "光影、雾气、背景音效与微尘细节如何共同编织出独特的‘场所感（Sense of Place）’？"
        ]
    },
    {
        "id": 78,
        "name_en": "Lens of Audio World",
        "name_cn": "听觉世界透镜",
        "category": "美学与感知",
        "tags": ["audio", "music", "immersion"],
        "questions": [
            "音效不仅在提供机制反馈，是否还在为世界注入生命与温度？",
            "音乐的动态切换是否精准踩中了玩家的情绪节拍？"
        ]
    },
    {
        "id": 79,
        "name_en": "Lens of Visual Hierarchy",
        "name_cn": "视觉层次透镜",
        "category": "美学与感知",
        "tags": ["visual", "ui", "framing"],
        "questions": [
            "画面的主要元素、次要元素与背景底色对比是否分明？",
            "玩家能否在 0.1 秒内从复杂场景中看清危险与目标？"
        ]
    },
    {
        "id": 80,
        "name_en": "Lens of Aesthetic Coherence",
        "name_cn": "美学连贯性透镜",
        "category": "美学与感知",
        "tags": ["aesthetics", "coherence", "art"],
        "questions": [
            "UI、角色建模、特效与场景美术在材质、色调与笔触上是否高度统一？"
        ]
    },
    {
        "id": 81,
        "name_en": "Lens of Sensory Immersion",
        "name_cn": "沉浸感知透镜",
        "category": "美学与感知",
        "tags": ["immersion", "sensory", "feel"],
        "questions": [
            "视听反馈能否激发玩家其他感官的联觉（如冰冷的触感、金属的酸涩、灼热的温度）？"
        ]
    },
    {
        "id": 82,
        "name_en": "Lens of Audio Resonance",
        "name_cn": "情绪共鸣声效透镜",
        "category": "美学与感知",
        "tags": ["audio", "emotion", "juice"],
        "questions": [
            "关键事件的音效（升级、绝杀、死亡）是否具有强烈的心理暗示与成瘾性？"
        ]
    },
    {
        "id": 83,
        "name_en": "Lens of Symbolism",
        "name_cn": "符号与暗示透镜",
        "category": "美学与感知",
        "tags": ["symbolism", "art", "theme"],
        "questions": [
            "游戏中的重要道具、建筑或颜色是否承载了隐喻与文化符号？",
            "这些符号如何潜移默化地传达深层主题？"
        ]
    },
    {
        "id": 84,
        "name_en": "Lens of Haptic Aesthetics",
        "name_cn": "触觉与手感美学透镜",
        "category": "美学与感知",
        "tags": ["game-feel", "haptics", "controller"],
        "questions": [
            "手柄震动的频率、强弱与方向是否精确对应了游戏内的物理动作？"
        ]
    },
    {
        "id": 85,
        "name_en": "Lens of Aesthetic Minimalism",
        "name_cn": "极简美学透镜",
        "category": "美学与感知",
        "tags": ["minimalism", "clarity", "art"],
        "questions": [
            "画面中是否存在可以删掉却不影响体验的冗余装饰？",
            "极简设计是否放大了核心体验的纯粹之美？"
        ]
    },

    # 九、 经济、系统动力学与平衡 (#86 ~ #95)
    {
        "id": 86,
        "name_en": "Lens of Economy",
        "name_cn": "虚拟经济透镜",
        "category": "经济与平衡",
        "tags": ["economy", "sources-sinks", "balance"],
        "questions": [
            "经济系统中的‘水龙头 (产出)’与‘沉没口 (消耗)’是否动态平衡？",
            "是否会出现恶性通货膨胀导致货币贬值？"
        ]
    },
    {
        "id": 87,
        "name_en": "Lens of Trade",
        "name_cn": "交易与流动性透镜",
        "category": "经济与平衡",
        "tags": ["economy", "trade", "market"],
        "questions": [
            "玩家之间或与 NPC 之间的交易规则是否创造了双赢与策略博弈？",
            "商品的流通速率是否健康？"
        ]
    },
    {
        "id": 88,
        "name_en": "Lens of Elegance",
        "name_cn": "优雅度透镜",
        "category": "经济与平衡",
        "tags": ["elegance", "simplicity", "rules", "nintendo"],
        "questions": [
            "游戏规则是否极简、纯粹，却能产生极为丰富深邃的变化？",
            "是否存在为了修补局部 bug 而生硬添加大量复杂例外规则的丑陋设计？"
        ]
    },
    {
        "id": 89,
        "name_en": "Lens of Character",
        "name_cn": "性格透镜",
        "category": "经济与平衡",
        "tags": ["identity", "uniqueness", "gameplay"],
        "questions": [
            "这款游戏在同品类中是否拥有不可替代的独特‘脾气’与辨识度？"
        ]
    },
    {
        "id": 90,
        "name_en": "Lens of Dynamic Balance",
        "name_cn": "动态平衡透镜",
        "category": "经济与平衡",
        "tags": ["balance", "feedback", "system"],
        "questions": [
            "当系统偏离稳态时，负反馈机制是否能自动将其拉回？",
            "领先者与落后者的差距是否维持在刺激的悬念区间？"
        ]
    },
    {
        "id": 91,
        "name_en": "Lens of System Convergence",
        "name_cn": "系统收敛透镜",
        "category": "经济与平衡",
        "tags": ["system", "convergence", "rules"],
        "questions": [
            "游戏机制是否确保每一局必然会走向终局，而不是无限拖延僵持？"
        ]
    },
    {
        "id": 92,
        "name_en": "Lens of Resource Circulation",
        "name_cn": "资源流转透镜",
        "category": "经济与平衡",
        "tags": ["economy", "resources", "circulation"],
        "questions": [
            "低阶闲置资源是否提供了向高阶资源转化的有效通道？",
            "资源的获取与消耗是否能带动多个系统的协同运转？"
        ]
    },
    {
        "id": 93,
        "name_en": "Lens of Vicious Loop Prevention",
        "name_cn": "恶性循环阻断透镜",
        "category": "经济与平衡",
        "tags": ["balance", "feedback", "deadlock"],
        "questions": [
            "玩家一旦遭遇挫败，是否会陷入‘没钱修装备 -> 无法打怪 -> 彻底弃坑’的死锁？",
            "系统是否设置了最低保底与防雪崩安全阀？"
        ]
    },
    {
        "id": 94,
        "name_en": "Lens of Probability Transparency",
        "name_cn": "概率透明度透镜",
        "category": "经济与平衡",
        "tags": ["probability", "clarity", "random"],
        "questions": [
            "玩家对随机事件的成功概率预期是否准确？",
            "是否有伪随机（PRD/保底）消除极度倒霉带来的负面体验？"
        ]
    },
    {
        "id": 95,
        "name_en": "Lens of Complexity Threshold",
        "name_cn": "复杂性阈值透镜",
        "category": "经济与平衡",
        "tags": ["complexity", "rules", "system"],
        "questions": [
            "新增的数值维度或系统是否带来了等比例的玩法乐趣提升？",
            "系统的复杂度是否突破了玩家心智承受的临界点？"
        ]
    },

    # 十、 动机、游戏化与长期留存 (#96 ~ #104)
    {
        "id": 96,
        "name_en": "Lens of Motivation",
        "name_cn": "动机透镜",
        "category": "动机与留存",
        "tags": ["motivation", "reward", "retention"],
        "questions": [
            "驱使玩家持续投入的根本动力是外在打卡奖励，还是纯粹的内在动机？",
            "机制设计是否在不经意间用外在奖励摧毁了内在乐趣（过度理由效应）？"
        ]
    },
    {
        "id": 97,
        "name_en": "Lens of Progress",
        "name_cn": "进度感透镜",
        "category": "动机与留存",
        "tags": ["progression", "retention", "reward"],
        "questions": [
            "玩家无论投入 5 分钟还是 5 小时，能否清晰感知到阶段性积累与成长里程碑？"
        ]
    },
    {
        "id": 98,
        "name_en": "Lens of Delight",
        "name_cn": "惊喜时刻透镜",
        "category": "动机与留存",
        "tags": ["delight", "easter-egg", "emotion"],
        "questions": [
            "游戏中是否有那些让人会心一笑、毫无功利性的彩蛋与温暖细节？"
        ]
    },
    {
        "id": 99,
        "name_en": "Lens of Sunk Cost & Commitment",
        "name_cn": "沉没成本与承诺透镜",
        "category": "动机与留存",
        "tags": ["retention", "psychology", "progression"],
        "questions": [
            "玩家在游戏中积累的心血（基地、角色、收藏）是否促成了对游戏世界的深层认同？",
            "这种认同是出于热爱还是被迫打卡的痛苦捆绑？"
        ]
    },
    {
        "id": 100,
        "name_en": "Lens of the Curiosity Gap",
        "name_cn": "好奇心缺口透镜",
        "category": "动机与留存",
        "tags": ["curiosity", "retention", "exploration"],
        "questions": [
            "在玩家准备关掉游戏的那一刻，是否留下了一个‘差一点就能完成’的悬念勾子？"
        ]
    },
    {
        "id": 101,
        "name_en": "Lens of Habit Formation",
        "name_cn": "习惯养成透镜",
        "category": "动机与留存",
        "tags": ["habit", "retention", "loop"],
        "questions": [
            "游戏的游玩节拍是否契合玩家现实生活中的固定场景与触发提示？"
        ]
    },
    {
        "id": 102,
        "name_en": "Lens of Cognitive Dissonance",
        "name_cn": "认知失调透镜",
        "category": "动机与留存",
        "tags": ["psychology", "decision", "story"],
        "questions": [
            "当玩家做出艰难的道德抉择后，游戏如何强化其对自身选择的认同感？"
        ]
    },
    {
        "id": 103,
        "name_en": "Lens of Social Proof",
        "name_cn": "社交证明透镜",
        "category": "动机与留存",
        "tags": ["social", "proof", "retention"],
        "questions": [
            "玩家能否看到好友或其他玩家的高光成就与热门打法？",
            "这种社群示范效应是否激发了新的尝试欲望？"
        ]
    },
    {
        "id": 104,
        "name_en": "Lens of Loss Aversion",
        "name_cn": "损失厌恶透镜",
        "category": "动机与留存",
        "tags": ["risk-reward", "psychology", "economy"],
        "questions": [
            "机制中潜在的失去（掉落装备、连击中断）是否被用于营造心跳刺激？",
            "损失惩罚是否过度导致玩家产生心理抗拒而放弃？"
        ]
    },

    # 十一、 商业、团队与终极检验 (#105 ~ #113)
    {
        "id": 105,
        "name_en": "Lens of Profit",
        "name_cn": "利润与商业模式透镜",
        "category": "商业与团队",
        "tags": ["business", "monetization", "pitch"],
        "questions": [
            "游戏的商业变现模式（买断制、F2P、订阅、DLC）是否尊重玩家体验？",
            "商业化手段是否侵蚀了游戏核心机制的纯粹性与平衡性？"
        ]
    },
    {
        "id": 106,
        "name_en": "Lens of Pitch",
        "name_cn": "宣传与卖点透镜",
        "category": "商业与团队",
        "tags": ["pitch", "marketing", "core"],
        "questions": [
            "能否用 10 秒钟向一个路人说清楚这款游戏为什么独一无二且不可错过？"
        ]
    },
    {
        "id": 107,
        "name_en": "Lens of Customer Value",
        "name_cn": "客户价值透镜",
        "category": "商业与团队",
        "tags": ["value", "customer", "business"],
        "questions": [
            "玩家花费的金钱与时间，是否换来了远超预期的精神愉悦与独特体验？"
        ]
    },
    {
        "id": 108,
        "name_en": "Lens of Team Dynamics",
        "name_cn": "团队协作透镜",
        "category": "商业与团队",
        "tags": ["team", "production", "management"],
        "questions": [
            "开发团队内部沟通是否顺畅？每个人对游戏愿景的理解是否完全同步？"
        ]
    },
    {
        "id": 109,
        "name_en": "Lens of Prototype Validation",
        "name_cn": "原型验证透镜",
        "category": "商业与团队",
        "tags": ["prototype", "playtesting", "production"],
        "questions": [
            "当前阶段的原型是否以最低成本验证了最致命的核心假设？"
        ]
    },
    {
        "id": 110,
        "name_en": "Lens of Risk Management",
        "name_cn": "风险管理透镜",
        "category": "商业与团队",
        "tags": ["risk", "production", "timeline"],
        "questions": [
            "项目中最大的技术、美术或设计不确定性是什么？",
            "是否有明确的降级备选方案？"
        ]
    },
    {
        "id": 111,
        "name_en": "Lens of Playtesting",
        "name_cn": "玩家测试透镜",
        "category": "商业与团队",
        "tags": ["playtesting", "feedback", "iteration"],
        "questions": [
            "我们是否定期引入从未接触过游戏的全新测试员进行盲测？",
            "我们是在观察玩家的真实行为，还是在试图替游戏辩护？"
        ]
    },
    {
        "id": 112,
        "name_en": "Lens of Vision Alignment",
        "name_cn": "愿景对齐透镜",
        "category": "商业与团队",
        "tags": ["vision", "pitch", "team"],
        "questions": [
            "随着开发推进，游戏是否偏离了最初打动人心的核心体验愿景？"
        ]
    },
    {
        "id": 113,
        "name_en": "Lens of the Secret Word",
        "name_cn": "魔法单词透镜",
        "category": "终极检验",
        "tags": ["core", "theme", "soul"],
        "questions": [
            "如果用一个最神圣、纯粹的词汇来定义这款游戏的灵魂，那个词是什么？",
            "我们的每一次修改，是否让这个词的光芒更加耀眼？"
        ]
    }
]

# 标签映射字典，便于别名查找
TAG_ALIASES: Dict[str, List[str]] = {
    "combat": ["combat", "verbs", "game-feel", "mastery", "skill"],
    "pacing": ["pacing", "tension", "flow", "progression"],
    "economy": ["economy", "sources-sinks", "reward", "trade", "circulation"],
    "puzzle": ["puzzle", "aha-moment", "exploration", "clarity"],
    "level": ["level", "space", "topology", "guidance", "framing"],
    "ui": ["ui", "ux", "diegetic", "accessibility", "visual"],
    "story": ["story", "narrative", "theme", "character", "world", "lore"],
    "social": ["social", "pvp", "coop", "multiplayer", "community", "teamwork"],
    "onboarding": ["onboarding", "invisible-tutorial", "cognitive-load", "clarity"],
    "balance": ["balance", "rules", "risk-reward", "feedback", "system"],
    "juice": ["juice", "game-feel", "hitstop", "vibration", "haptics"],
    "core": ["core", "experience", "theme", "pitch", "soul", "vision"],
    "business": ["business", "monetization", "pitch", "value", "profit"]
}

# 10 组经典场景透镜特战小队预设 (Synergy Bundles)
SYNERGY_BUNDLES: Dict[str, Dict[str, Any]] = {
    "combat_slump": {
        "name_cn": "战斗枯燥与手感迟滞特战队",
        "description": "针对动作单调、打击感欠缺、博弈乏味、操作延迟或反馈不足",
        "lens_ids": [35, 26, 44, 38, 47],
        "aliases": ["combat", "action", "battle", "combat_slump"]
    },
    "onboarding_drop": {
        "name_cn": "开局流失与上手断崖特战队",
        "description": "针对新手劝退、说明书繁重、初始目标迷茫、认知负荷过载",
        "lens_ids": [1, 36, 31, 39, 15],
        "aliases": ["onboarding", "tutorial", "beginner", "onboarding_drop"]
    },
    "dominant_strategy": {
        "name_cn": "套路单一与支配策略泛滥特战队",
        "description": "针对玩家无脑复读单一最优解、流派同质化、缺少策略抉择",
        "lens_ids": [32, 33, 28, 88],
        "aliases": ["strategy", "dominant", "exploit", "meta", "dominant_strategy"]
    },
    "endgame_burnout": {
        "name_cn": "长线枯竭与终局目标丧失特战队",
        "description": "针对后期刷刷刷疲倦、长线追求断层、虚拟资产贬值",
        "lens_ids": [5, 96, 97, 99, 100],
        "aliases": ["retention", "endgame", "burnout", "longterm", "endgame_burnout"]
    },
    "puzzle_obscure": {
        "name_cn": "解谜晦涩与挫败卡关特战队",
        "description": "针对谜题无从下手、机械试错、缺少顿悟、提示粗暴",
        "lens_ids": [4, 42, 41, 43],
        "aliases": ["puzzle", "riddle", "obscure", "puzzle_obscure"]
    },
    "social_cold": {
        "name_cn": "社交死气与组队缺乏动力特战队",
        "description": "针对多人合作缺乏粘性、玩家零交流、搭便车现象严重",
        "lens_ids": [51, 52, 55, 59, 61],
        "aliases": ["social", "multiplayer", "coop", "guild", "social_cold"]
    },
    "pacing_flat": {
        "name_cn": "关卡冗长平淡与疲劳轰炸特战队",
        "description": "针对心流单调无起伏、高潮平淡、长跑图垃圾时间过多",
        "lens_ids": [38, 31, 2, 27],
        "aliases": ["pacing", "fatigue", "rhythm", "sawtooth", "pacing_flat"]
    },
    "immersion_break": {
        "name_cn": "世界观出戏与玩法叙事割裂特战队",
        "description": "针对机制与故事冲突 (Ludonarrative Dissonance)、UI 破坏沉浸",
        "lens_ids": [7, 8, 9, 70, 76],
        "aliases": ["immersion", "narrative", "story_clash", "dissonance", "immersion_break"]
    },
    "liveops_churn": {
        "name_cn": "长线运营流失与经济崩盘特战队",
        "description": "针对数值恶性通胀、付费抽卡反感、活动枯燥、资源断流",
        "lens_ids": [88, 97, 98, 103, 105],
        "aliases": ["liveops", "economy", "f2p", "monetization", "churn", "liveops_churn"]
    },
    "difficulty_spike": {
        "name_cn": "难度骤增与挫败失控特战队",
        "description": "针对关卡难度陡峭、容错率过低、新手被连续劝退",
        "lens_ids": [26, 31, 37, 40],
        "aliases": ["difficulty", "spike", "hardcore", "balance_fail", "difficulty_spike"]
    }
}

# 核心透镜协同关联图谱 (Synergy Graph: Top Companion Lenses)
SYNERGY_GRAPH: Dict[int, List[int]] = {
    1: [6, 8, 9, 10],       # 基础体验 -> 终极问题、统一主题、全息设计、倾听
    2: [3, 4, 38, 77],      # 惊喜 -> 乐趣、好奇心、节奏、愉悦
    3: [1, 2, 31, 35],      # 乐趣 -> 基础体验、惊喜、心流、技巧
    4: [41, 42, 43, 63],    # 好奇心 -> 渐进展示、谜题、间接控制、世界构建
    5: [86, 88, 96, 99],    # 内在价值 -> 状态机、水龙头/沉没口、动机、沉没投入
    6: [1, 8, 105, 113],    # 终极问题 -> 基础体验、统一主题、商业可行性、魔法单词
    7: [8, 9, 70, 76],      # 四元组 -> 统一主题、全息设计、故事世界、氛围
    8: [1, 7, 9, 113],      # 统一主题 -> 基础体验、四元组、全息设计、魔法单词
    9: [7, 8, 113],         # 全息设计 -> 四元组、统一主题、魔法单词
    15: [36, 39, 44],       # 心智模型 -> 隐性教程、界面、角色控制
    21: [43, 45, 63],       # 空间 -> 间接控制、环境指引、世界构建
    26: [31, 35, 37, 40],   # 挑战 -> 心流、技巧、隐性容错、动态难度 DDA
    28: [32, 35, 87],       # 偶然 -> 有意义的选择、技巧、概率
    31: [26, 35, 38, 40],   # 心流 -> 挑战、技巧、节奏、动态难度
    32: [28, 33, 35, 88],   # 有意义的选择 -> 偶然、三角法则、技巧、经济水龙头
    33: [32, 35, 89],       # 三角法则 -> 有意义的选择、技巧、对称性
    35: [26, 31, 44, 47],   # 技巧 -> 挑战、心流、角色控制、触觉反馈
    36: [1, 15, 39, 43],    # 隐性教程 -> 基础体验、心智模型、界面、间接控制
    37: [26, 31, 44],       # 隐性容错 -> 挑战、心流、角色控制
    38: [2, 27, 31, 78],    # 节奏 -> 惊喜、紧迫感、心流、重音与高潮
    39: [15, 36, 44, 48],   # 界面 -> 心智模型、隐性教程、角色控制、信息可见性
    40: [26, 31, 37],       # 动态难度 -> 挑战、心流、隐性容错
    42: [4, 41, 43],        # 谜题 -> 好奇心、渐进展示、间接控制
    43: [21, 36, 41, 76],   # 间接控制 -> 空间、隐性教程、渐进展示、氛围
    44: [35, 37, 39, 47],   # 角色控制 -> 技巧、隐性容错、界面、触觉反馈
    47: [35, 44, 76],       # 触觉反馈 -> 技巧、角色控制、氛围
    51: [52, 53, 55],       # 竞争 -> 合作、公平、团队
    52: [51, 55, 59],       # 合作 -> 竞争、团队、社区
    70: [7, 8, 71, 76],     # 故事世界 -> 四元组、统一主题、角色欲望、氛围
    88: [5, 32, 97, 105],   # 经济水龙头 -> 内在价值、有意义的选择、奖励时刻表、商业
    96: [5, 31, 97, 99],    # 动机 -> 内在价值、心流、奖励时刻表、沉没投入
    97: [5, 28, 88, 96],    # 奖励时刻表 -> 内在价值、偶然、经济水龙头、动机
    99: [5, 96, 97, 100],   # 沉没投入 -> 内在价值、动机、奖励时刻表、终极目标
    105: [5, 6, 88, 106],   # 商业可行性 -> 内在价值、终极问题、经济水龙头、受众画像
    113: [1, 8, 9, 100]     # 魔法单词 -> 基础体验、统一主题、全息设计、终极目标
}

# 12 维平衡维度官方定义与调优建议
BALANCE_DIMENSIONS: List[Dict[str, str]] = [
    {"name": "1. 技巧 vs 偶然 (Skill vs Chance)", "advice": "平衡输入随机与操作空间，确保高风险决策具备合理容错。"},
    {"name": "2. 脑力 vs 体力 (Head vs Hands)", "advice": "明确目标受众画像，避免在深度策略中突然插入苛刻的毫秒级 QTE。"},
    {"name": "3. 竞争 vs 合作 (Competition vs Coop)", "advice": "防止赢家过早滚雪球无解；合作模式需设计互补分工，杜绝无脑搭便车。"},
    {"name": "4. 简短 vs 漫长 (Short vs Long)", "advice": "单局时长需契合受众碎片化习惯；长流程中增加高密度阶段存档与休息区。"},
    {"name": "5. 奖励 vs 惩罚 (Rewards vs Punishments)", "advice": "惩罚必须具备教育意义（明白为何死）；杜绝谋杀玩家不可逆的时间。"},
    {"name": "6. 自由 vs 控制 (Freedom vs Control)", "advice": "构建'有边界的游乐场'，宏观目标明确，但在解题战术与探索上充分放权。"},
    {"name": "7. 简单 vs 复杂 (Simple vs Complex)", "advice": "坚守'易于上手，难于精通'，追求涌现复杂性，剪除臃肿冗杂规则。"},
    {"name": "8. 短期 vs 长期目标 (Short vs Long Goals)", "advice": "搭建秒级/分级/小时级/终局级四层嵌套目标网，让玩家时刻有驱动力。"},
    {"name": "9. 有意义的选择 (Meaningful Choices)", "advice": "破除单一统治级最优解 (Dominant Strategy)，引入情境克制与非对称代价。"},
    {"name": "10. 动态难度 DDA (Dynamic Difficulty)", "advice": "平滑难度阶梯；后台动态补偿绝不可被玩家察觉，捍卫战胜成就感。"},
    {"name": "11. 经济水龙头/沉没口 (Sources vs Sinks)", "advice": "严控通胀率（1.05~1.15倍产销比），杜绝资源断流死锁与金币泛滥。"},
    {"name": "12. 细节 vs 想象留白 (Detail vs Imagination)", "advice": "精准展示 10% 核心细节，将 90% 脑补空间留给玩家，提升艺术余韵。"}
]


def find_bundle(bundle_query: str) -> Optional[Dict[str, Any]]:
    """根据名称或别名查找透镜特战小队"""
    q = bundle_query.strip().lower()
    for key, data in SYNERGY_BUNDLES.items():
        if q == key.lower() or q in [a.lower() for a in data.get("aliases", [])]:
            return data
    return None


def find_related_lenses(lens_id: int) -> List[Dict[str, Any]]:
    """根据透镜 ID 查找其协同关联透镜"""
    related_ids = SYNERGY_GRAPH.get(lens_id, [])
    if not related_ids:
        # 如果未在核心图中定义，则默认选取同分类下的其他透镜
        target = next((l for l in LENSES_DB if l["id"] == lens_id), None)
        if target:
            related_ids = [
                l["id"] for l in LENSES_DB
                if l["category"] == target["category"] and l["id"] != lens_id
            ][:3]
    return [l for l in LENSES_DB if l["id"] in related_ids]


def find_lenses(
    tag: Optional[str] = None,
    query: Optional[str] = None,
    category: Optional[str] = None,
    ids: Optional[List[int]] = None,
    bundle: Optional[str] = None
) -> List[Dict[str, Any]]:
    """根据 ID、标签、关键词、分类或特战小队精准检索透镜"""
    if bundle:
        b_data = find_bundle(bundle)
        if b_data:
            return [l for l in LENSES_DB if l["id"] in b_data["lens_ids"]]
        return []

    if ids:
        return [l for l in LENSES_DB if l["id"] in ids]

    results = LENSES_DB

    if category:
        c_lower = category.lower()
        results = [l for l in results if c_lower in l["category"].lower()]

    if tag:
        tag_lower = tag.lower()
        matched_tags = TAG_ALIASES.get(tag_lower, [tag_lower])
        results = [
            l for l in results
            if any(t in l["tags"] for t in matched_tags)
        ]

    if query:
        q = query.lower()
        results = [
            l for l in results
            if q in l["name_cn"].lower()
            or q in l["name_en"].lower()
            or q in l["category"].lower()
            or any(q in ques.lower() for ques in l["questions"])
        ]

    return results


def evaluate_balance_rubric(scores: List[float]) -> Dict[str, Any]:
    """
    评估 12 维游戏平衡打分 (1~5分)，生成雷达分析图与高危失衡项诊断报告。
    """
    if len(scores) != 12:
        raise ValueError(f"必须精确提供 12 个维度的打分 (当前收到 {len(scores)} 个)")

    for s in scores:
        if not (1.0 <= s <= 5.0):
            raise ValueError(f"打分必须在 1.0 到 5.0 之间 (异常分值: {s})")

    avg_score = sum(scores) / 12.0
    min_score = min(scores)
    max_score = max(scores)

    high_risk_items: List[Dict[str, Any]] = []
    dimension_reports: List[Dict[str, Any]] = []

    for idx, s in enumerate(scores):
        dim_info = BALANCE_DIMENSIONS[idx]
        is_risk = (s <= 2.5)
        item = {
            "index": idx + 1,
            "name": dim_info["name"],
            "score": s,
            "is_risk": is_risk,
            "advice": dim_info["advice"]
        }
        dimension_reports.append(item)
        if is_risk:
            high_risk_items.append(item)

    # 渲染 ASCII 柱状图
    ascii_bars: List[str] = []
    ascii_bars.append("=" * 76)
    ascii_bars.append("📊 12 维游戏平衡雷达评估报告 (12-Dimension Balance Rubric Evaluation)")
    ascii_bars.append("=" * 76)
    ascii_bars.append(f"{'维度名称':<44} {'得分':<6} {'状态':<12} {'可视化'}")
    ascii_bars.append("-" * 76)

    for item in dimension_reports:
        s = item["score"]
        full_stars = int(round(s))
        empty_stars = 5 - full_stars
        star_str = "★" * full_stars + "☆" * empty_stars
        status = "🔴 严重失衡" if s <= 2.0 else ("🟡 存在隐患" if s <= 2.5 else "🟢 健康良好")
        ascii_bars.append(f"{item['name']:<44} {s:4.1f}  {status:<12} [{star_str}]")

    ascii_bars.append("-" * 76)
    ascii_bars.append(f"📈 综合平均健康度: {avg_score:.2f} / 5.0  (最高: {max_score:.1f}, 最低: {min_score:.1f})")
    ascii_bars.append(f"⚠️ 高危失衡项: {len(high_risk_items)} 项")
    
    if high_risk_items:
        ascii_bars.append("\n🚨 重点调优与外科手术建议:")
        for r in high_risk_items:
            ascii_bars.append(f"  • 【{r['name']}】(得分 {r['score']:.1f}): {r['advice']}")
    else:
        ascii_bars.append("\n🎉 系统整体处于高度平衡健康状态！请继续保持心流通道的动态张力。")
    ascii_bars.append("=" * 76)

    formatted_text = "\n".join(ascii_bars)

    return {
        "average_score": round(avg_score, 2),
        "min_score": min_score,
        "max_score": max_score,
        "high_risk_count": len(high_risk_items),
        "high_risk_items": high_risk_items,
        "dimension_reports": dimension_reports,
        "formatted_text": formatted_text
    }


def run_triage_wizard(interactive: bool = True) -> Optional[Dict[str, Any]]:
    """交互式或自动诊断向导"""
    print("=" * 70)
    print("🩺 《透镜之书》设计病灶快速问诊向导 (Interactive Triage Wizard)")
    print("=" * 70)
    print("请选择您当前遇到的最核心设计瓶颈类别：")
    
    bundle_keys = list(SYNERGY_BUNDLES.keys())
    for idx, k in enumerate(bundle_keys, 1):
        b = SYNERGY_BUNDLES[k]
        print(f"  [{idx:2d}] {b['name_cn']} ({k})")
        print(f"       ↳ {b['description']}")

    if not interactive:
        return None

    try:
        choice = input("\n👉 请输入序号 (1~10) 或按 Ctrl+C 退出: ").strip()
        if not choice:
            return None
        choice_idx = int(choice) - 1
        if 0 <= choice_idx < len(bundle_keys):
            selected_key = bundle_keys[choice_idx]
            return SYNERGY_BUNDLES[selected_key]
        else:
            print("❌ 无效的选项序号。")
            return None
    except (ValueError, KeyboardInterrupt, EOFError):
        print("\n已退出问诊向导。")
        return None


def format_markdown(lenses: List[Dict[str, Any]]) -> str:
    lines = [
        "# 🔍 透镜靶向问诊诊断卡 (Lens Diagnostic Card)",
        "",
        f"> 本次问诊共调阅 **{len(lenses)}** 副透镜，请针对以下问题逐项质询当前游戏机制：",
        ""
    ]
    for l in lenses:
        related = SYNERGY_GRAPH.get(l['id'], [])
        related_str = ", ".join([f"#{rid}" for rid in related]) if related else "无"
        lines.append(f"### 【#{l['id']} {l['name_cn']} ({l['name_en']})】")
        lines.append(f"- **分类**: {l['category']} | **标签**: `{', '.join(l['tags'])}` | **协同关联透镜**: {related_str}")
        lines.append("- **核心审问提问**:")
        for idx, q in enumerate(l['questions'], 1):
            lines.append(f"  {idx}. {q}")
        lines.append("- **当前设计病灶诊断**: *[在此处填写针对当前机制的穿透分析]*")
        lines.append("- **外科手术式改进建议**: *[在此处填写具体的规则/手感/关卡调整方案]*")
        lines.append("")
    return "\n".join(lines)


def format_yaml_payload(lenses: List[Dict[str, Any]]) -> str:
    """导出与 PIPELINE_ROUTING 兼容的标准契约载荷格式"""
    lens_names = [f"#{l['id']} {l['name_cn']}" for l in lenses]
    lines = [
        "payload_type: FullSystemAudit",
        "version: \"1.0\"",
        f"active_lenses: {lens_names}",
        "elemental_tetrad_balance:",
        "  mechanics: \"[机制健康度与选择意义]\"",
        "  story: \"[故事主题与玩法协同]\"",
        "  aesthetics: \"[视听层次与沉浸反馈]\"",
        "  technology: \"[帧率与操作性能预算]\"",
        "surgical_fixes:",
        "  keep: [\"保留的核心乐趣动作\"]",
        "  cut: [\"剪除的认知负荷冗余\"]",
        "  tune: [\"精调的参数与补偿规则\"]"
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="The Art of Game Design: 113 Lenses Picker CLI")
    parser.add_argument("--random", "-r", type=int, help="随机抽取 N 个透镜 (抽卡模式)")
    parser.add_argument("--tag", "-t", type=str, help="按病灶标签筛选 (如 combat, pacing, economy, puzzle, level, ui, story, social, balance, juice, core, business)")
    parser.add_argument("--query", "-q", type=str, help="按关键词模糊检索透镜")
    parser.add_argument("--category", "-c", type=str, help="按大类筛选 (如 基础体验, 挑战与心流, 社交与竞争, 世界构建与叙事, 经济与平衡 等)")
    parser.add_argument("--id", nargs="+", type=int, help="按透镜编号查询 (如 --id 1 8 31 113)")
    parser.add_argument("--bundle", "-b", type=str, help="调用预设透镜特战小队 (如 combat_slump, onboarding_drop, dominant_strategy, liveops_churn 等)")
    parser.add_argument("--list-bundles", action="store_true", help="列出所有预设的透镜协同特战小队")
    parser.add_argument("--related", type=int, help="查询指定透镜的协同关联推荐透镜 (如 --related 31)")
    parser.add_argument("--rubric-eval", type=str, help="输入 12 维平衡打分进行雷达评估与高危报警 (如 --rubric-eval '4,2,5,3,2,4,3,5,2,4,3,4')")
    parser.add_argument("--triage", action="store_true", help="启动交互式设计病灶问诊向导")
    parser.add_argument("--list", "-l", action="store_true", help="列出数据库中所有 113 个透镜")

    # 双向契约管道输入
    parser.add_argument("--from-payload", "--from_payload", "-i", type=str, help="从文件路径、原始字符串或 stdin ('-') 载入上游标准契约 YAML/JSON 载荷并智能匹配透镜")

    parser.add_argument("--export-md", "--export_md", action="store_true", help="输出为 Markdown 诊断卡格式")
    parser.add_argument("--export-yaml", "--export_yaml", action="store_true", help="输出为 PIPELINE_ROUTING 标准 YAML 契约格式")
    parser.add_argument("--export-json", "--export_json", action="store_true", help="输出为 JSON 结构化数据")

    args = parser.parse_args()

    # 处理双向管道输入
    loaded_payload = None
    if args.from_payload:
        loaded_payload = parse_payload_data(args.from_payload)
        if loaded_payload:
            p_type = loaded_payload.get("payload_type", "Unknown")
            print(f"📥 成功载入上游契约载荷 [{p_type}]")

            # 1. 若载荷中直接含有 active_lenses
            if "active_lenses" in loaded_payload:
                raw_lenses = loaded_payload["active_lenses"]
                extracted_ids = []
                for item in raw_lenses:
                    if isinstance(item, int):
                        extracted_ids.append(item)
                    elif isinstance(item, str):
                        m = re.search(r"#?(\d+)", item)
                        if m:
                            extracted_ids.append(int(m.group(1)))
                if extracted_ids:
                    args.id = extracted_ids

            # 2. 根据上游契约类型智能推荐特战透镜
            elif p_type == "SpatialTopologyAndEncounters" and not args.id and not args.bundle:
                args.id = [21, 43, 38, 31, 37] # 空间、间接控制、节奏、心流、隐性容错
            elif p_type == "ToyAndKinematics" and not args.id and not args.bundle:
                args.id = [44, 35, 37, 26, 2]  # 控制感、技巧、隐性容错、挑战、惊喜
            elif p_type == "ConceptAndFormalElements" and not args.id and not args.bundle:
                args.id = [1, 6, 8, 9, 3]     # 基础体验、终极问题、统一主题、全息设计、乐趣

    if args.list_bundles:
        print("=" * 70)
        print("🛡️ 预设透镜协同特战小队清单 (Lens Synergy Bundles)")
        print("=" * 70)
        for k, v in SYNERGY_BUNDLES.items():
            lenses_str = ", ".join([f"#{lid}" for lid in v["lens_ids"]])
            print(f"\n🏷️ 【{v['name_cn']}】(`{k}`)")
            print(f"   ↳ 病灶描述: {v['description']}")
            print(f"   ↳ 协同透镜: {lenses_str}")
        print("\n" + "=" * 70)
        return

    if args.rubric_eval:
        try:
            raw_scores = [float(x.strip()) for x in args.rubric_eval.replace("，", ",").split(",") if x.strip()]
            eval_res = evaluate_balance_rubric(raw_scores)
            if args.export_json:
                print(json.dumps(eval_res, indent=2, ensure_ascii=False))
                return
            print(eval_res["formatted_text"])
            return
        except Exception as e:
            print(f"❌ 12 维平衡评估失败: {e}")
            sys.exit(1)

    if args.triage:
        bundle_res = run_triage_wizard(interactive=True)
        if bundle_res:
            selected = [l for l in LENSES_DB if l["id"] in bundle_res["lens_ids"]]
            print(f"\n✅ 已成功匹配特战小队: 【{bundle_res['name_cn']}】\n")
            if args.export_md:
                print(format_markdown(selected))
            elif args.export_json:
                print(json.dumps({"bundle": bundle_res, "lenses": selected}, indent=2, ensure_ascii=False))
            else:
                for l in selected:
                    print(f"【#{l['id']} {l['name_cn']}】: {', '.join(l['questions'])}")
        return

    if args.related:
        target_lens = next((l for l in LENSES_DB if l["id"] == args.related), None)
        if not target_lens:
            print(f"❌ 未找到透镜 #{args.related}")
            sys.exit(1)
        related = find_related_lenses(args.related)
        if args.export_json:
            print(json.dumps({"target": target_lens, "related": related}, indent=2, ensure_ascii=False))
            return
        print("=" * 70)
        print(f"🔗 透镜 【#{target_lens['id']} {target_lens['name_cn']}】 的协同推荐透镜 (Synergy Lenses)")
        print("=" * 70)
        for r in related:
            print(f"\n【#{r['id']} {r['name_cn']} | {r['name_en']}】")
            print(f"📁 类别: {r['category']}  🏷️ 标签: {', '.join(r['tags'])}")
            print(f"❓ 核心质询: {r['questions'][0]}")
        print("\n" + "=" * 70)
        return

    selected: List[Dict[str, Any]] = []

    if args.bundle:
        b_data = find_bundle(args.bundle)
        if not b_data:
            print(f"❌ 未找到特战小队: '{args.bundle}'。请使用 --list-bundles 查看所有可用小队。")
            sys.exit(1)
        selected = [l for l in LENSES_DB if l["id"] in b_data["lens_ids"]]
    elif args.random:
        n = min(max(1, args.random), len(LENSES_DB))
        selected = random.sample(LENSES_DB, n)
    elif args.id:
        selected = find_lenses(ids=args.id)
    elif args.tag or args.query or args.category:
        selected = find_lenses(tag=args.tag, query=args.query, category=args.category)
    elif args.list:
        selected = LENSES_DB
    else:
        # 默认随机抽取 3 个透镜
        selected = random.sample(LENSES_DB, 3)

    if not selected:
        print("❌ 未找到匹配的透镜。请尝试其他标签、大类或关键词。")
        sys.exit(1)

    if args.export_yaml:
        print(format_yaml_payload(selected))
    elif args.export_md:
        print(format_markdown(selected))
    elif args.export_json:
        print(json.dumps({"lenses": selected}, indent=2, ensure_ascii=False))
    else:
        print("=" * 70)
        print(f"🎯 透镜精选结果 (共 {len(selected)} 个透镜 / 数据库总计 {len(LENSES_DB)} 个)")
        print("=" * 70)
        for l in selected:
            related_ids = SYNERGY_GRAPH.get(l['id'], [])
            rel_str = f"  (🔗 协同关联: {', '.join(['#' + str(i) for i in related_ids])})" if related_ids else ""
            print(f"\n【#{l['id']} {l['name_cn']} | {l['name_en']}】{rel_str}")
            print(f"📁 类别: {l['category']}  🏷️ 标签: {', '.join(l['tags'])}")
            print("❓ 核心质询:")
            for idx, q in enumerate(l['questions'], 1):
                print(f"   {idx}. {q}")
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

