#!/usr/bin/env python3
"""
The Art of Game Design: 113 Lenses Picker & Diagnostic CLI Tool
基于 Jesse Schell《游戏设计的艺术：透镜之书》113 全景透镜的智能检索、靶向推荐与随机抽卡工具。

Usage:
    python lens_picker.py --random 3
    python lens_picker.py --tag combat
    python lens_picker.py --tag pacing --export-md
    python lens_picker.py --query "好奇心"
    python lens_picker.py --id 1 8 31
"""

import argparse
import random
import sys
from typing import List, Dict, Any

# 确保在 Windows 控制台下正确输出 UTF-8
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 113 全景透镜数据库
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
    # 六、 社交、竞争与社区生态 (#51 ~ #60)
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
    # 七、 故事、叙事与角色 (#63 ~ #70)
    {
        "id": 63,
        "name_en": "Lens of the Story Machine",
        "name_cn": "故事机器透镜",
        "category": "故事与叙事",
        "tags": ["story", "narrative", "emergence"],
        "questions": [
            "系统是在强行灌输死板剧本，还是像‘故事生成器’让玩家在交互中自发产生传奇？"
        ]
    },
    {
        "id": 68,
        "name_en": "Lens of Narrative Tension",
        "name_cn": "叙事张力透镜",
        "category": "故事与叙事",
        "tags": ["story", "pacing", "tension"],
        "questions": [
            "推动故事前进的核心悬念与戏剧危机是什么？",
            "叙事张力的高潮是否与游戏中最艰难的机制 Boss 战精确重合？"
        ]
    },
    # 九、 经济与系统动力学 (#86 ~ #95)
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
    # 十、 动机与长期留存 (#96 ~ #100)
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
    # 十一、 终极秘密 (#113)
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
TAG_ALIASES = {
    "combat": ["combat", "verbs", "game-feel", "mastery"],
    "pacing": ["pacing", "tension", "flow"],
    "economy": ["economy", "sources-sinks", "reward"],
    "puzzle": ["puzzle", "aha-moment", "exploration"],
    "level": ["level", "space", "topology", "guidance"],
    "ui": ["ui", "ux", "diegetic", "accessibility"],
    "story": ["story", "narrative", "theme"],
    "onboarding": ["onboarding", "invisible-tutorial", "cognitive-load"],
    "balance": ["balance", "rules", "risk-reward", "feedback"],
    "juice": ["juice", "game-feel", "hitstop", "vibration"]
}


def find_lenses(tag: str = None, query: str = None, ids: List[int] = None) -> List[Dict[str, Any]]:
    results = []
    if ids:
        results = [l for l in LENSES_DB if l["id"] in ids]
        return results

    if tag:
        tag_lower = tag.lower()
        matched_tags = TAG_ALIASES.get(tag_lower, [tag_lower])
        results = [
            l for l in LENSES_DB
            if any(t in l["tags"] for t in matched_tags)
        ]
        return results

    if query:
        q = query.lower()
        results = [
            l for l in LENSES_DB
            if q in l["name_cn"].lower()
            or q in l["name_en"].lower()
            or q in l["category"].lower()
            or any(q in ques.lower() for ques in l["questions"])
        ]
        return results

    return LENSES_DB


def format_markdown(lenses: List[Dict[str, Any]]) -> str:
    lines = [
        "# 🔍 透镜靶向问诊诊断卡 (Lens Diagnostic Card)",
        "",
        f"> 本次问诊共调阅 **{len(lenses)}** 副透镜，请针对以下问题逐项质询当前游戏机制：",
        ""
    ]
    for l in lenses:
        lines.append(f"### 【#{l['id']} {l['name_cn']} ({l['name_en']})】")
        lines.append(f"- **分类**: {l['category']} | **标签**: `{', '.join(l['tags'])}`")
        lines.append("- **核心审问提问**:")
        for idx, q in enumerate(l['questions'], 1):
            lines.append(f"  {idx}. {q}")
        lines.append("- **当前设计病灶诊断**: *[在此处填写针对当前机制的穿透分析]*")
        lines.append("- **外科手术式改进建议**: *[在此处填写具体的规则/手感/关卡调整方案]*")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="The Art of Game Design: 113 Lenses Picker CLI")
    parser.add_argument("--random", "-r", type=int, help="随机抽取 N 个透镜 (抽卡模式)")
    parser.add_argument("--tag", "-t", type=str, help="按病灶标签筛选 (如 combat, pacing, economy, puzzle, level, ui, story, balance, juice)")
    parser.add_argument("--query", "-q", type=str, help="按关键词模糊检索透镜")
    parser.add_argument("--id", nargs="+", type=int, help="按透镜编号查询 (如 --id 1 8 31)")
    parser.add_argument("--list", "-l", action="store_true", help="列出数据库中所有透镜")
    parser.add_argument("--export-md", action="store_true", help="输出为 Markdown 诊断卡格式")

    args = parser.parse_args()

    selected: List[Dict[str, Any]] = []

    if args.random:
        n = min(args.random, len(LENSES_DB))
        selected = random.sample(LENSES_DB, n)
    elif args.id:
        selected = find_lenses(ids=args.id)
    elif args.tag:
        selected = find_lenses(tag=args.tag)
    elif args.query:
        selected = find_lenses(query=args.query)
    elif args.list:
        selected = LENSES_DB
    else:
        # 默认随机抽取 3 个透镜
        selected = random.sample(LENSES_DB, 3)

    if not selected:
        print("❌ 未找到匹配的透镜。请尝试其他标签或关键词。")
        sys.exit(1)

    if args.export_md:
        print(format_markdown(selected))
    else:
        print("=" * 60)
        print(f"🎯 透镜精选结果 (共 {len(selected)} 个透镜)")
        print("=" * 60)
        for l in selected:
            print(f"\n【#{l['id']} {l['name_cn']} | {l['name_en']}】")
            print(f"📁 类别: {l['category']}  🏷️ 标签: {', '.join(l['tags'])}")
            print("❓ 核心质问:")
            for idx, q in enumerate(l['questions'], 1):
                print(f"   {idx}. {q}")
        print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
