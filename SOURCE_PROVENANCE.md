# Source Provenance and Calibration Policy / 来源与校准规范

> Last reviewed / 最近审阅：2026-08-30

## Scope / 适用范围

This repository is a **prototype and decision-support toolkit**. Its prompts, heuristics, numerical presets, diagnostic thresholds, and generated engine snippets are starting points for white-box prototyping. They are not authoritative production specifications and must be calibrated in the target engine and validated through playtesting.

本仓库是一个**原型设计与决策辅助工具集**。其中的提示词、启发式规则、数值预设、诊断阈值与引擎代码片段均用于白盒阶段起步，不构成权威生产规范；所有结果都必须在目标引擎中校准，并通过玩家测试验证。

## Provenance classes / 来源分类

Every knowledge statement should be interpreted as one of the following:

1. **Book-derived synthesis / 书籍方法论整理**：paraphrased conceptual synthesis; consult the original work for authoritative wording and context.
2. **Public industry practice / 公开行业实践**：a generalized summary of publicly discussed workflows; applicability varies by genre, engine, team, and platform.
3. **Repository heuristic / 仓库启发式规则**：thresholds, presets, mappings, and formulas authored for this toolkit. These require project-specific calibration.
4. **Generated example / 生成示例**：illustrative content, not a factual claim about a specific studio or title.

Unless a section explicitly identifies a source and location, concrete numerical thresholds should be treated as **repository heuristics**, not universal standards.

若章节未明确标注来源位置，所有具体数值阈值均应视为**仓库自定义启发式规则**，而不是通用行业标准。

## Primary bibliography / 核心书目

- Jesse Schell, *The Art of Game Design: A Book of Lenses*.
- Tracy Fullerton, *Game Design Workshop: A Playcentric Approach to Creating Innovative Games*.
- Christopher W. Totten, *An Architectural Approach to Level Design*.
- Rudolf Kremers, *Level Design: Concept, Theory, and Practice*.

The repository also discusses publicly attributed design ideas associated with Nintendo creators and studios such as Valve, Ubisoft, Naughty Dog, and Arkane. Those references are explanatory summaries rather than claims of access to private internal documentation.

仓库亦整理了公开讨论中与任天堂设计者以及 Valve、Ubisoft、Naughty Dog、Arkane 等工作室相关的方法论。这些内容属于解释性归纳，不代表获取或复刻任何未公开内部文档。

## Contribution requirements / 贡献要求

When adding or changing a rule:

- mark it as book-derived, public practice, repository heuristic, or generated example;
- add title/author/chapter or a stable public source when available;
- state the applicable genre, camera, movement model, and engine assumptions;
- include a confidence level: `reference`, `tested`, or `experimental`;
- accompany numerical changes with tests or calibration notes.
