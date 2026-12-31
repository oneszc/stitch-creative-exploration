---
name: stitch-creative-exploration
description: "Decoupled UI creative exploration workflow distilled from Google Labs' paper 'Enabling Creative Exploration for Vibe Design Agents' (arXiv:2609.15078). Use when building landing pages, web apps, or UI prototypes and you want to avoid repetitive AI-template convergence by separating structured visual exploration (Safe / Premium / Experimental themes + visual asset directions with external temperature sampling) from downstream code implementation."
---

# Stitch Creative Exploration（Google 论文解耦式 UI 创意探索）

本 Skill 提炼自 Google Labs 论文 *Enabling Creative Exploration for Vibe Design Agents*（`arXiv:2609.15078`, v4, 2026-12）。

核心机制与市面上靠“长清单禁令”反同质化的提示词不同，它只做一件事：**把「视觉探索」和「写代码」彻底拆开，并用外部脚本做温度抽签，不碰写代码时的稳定性。**

---

## 执行铁律（必须按三阶段顺序执行，禁止跳过）

在写任何业务页面代码（HTML / CSS / JSX / Vue 等）之前，**必须**先完成阶段一与阶段二。

---

## 阶段一：前置规划（Pre-Pass Exploration）

收到用户的页面需求后，**不要直接写页面代码**。先围绕用户需求，构建两条彼此独立的探索分支，每条分支提出 **3 档结构化候选方案**：`Safe`（稳妥常规）、`Premium`（精致克制）、`Experimental`（出人意料/有鲜明立场），并为每一档标出代表“常规程度”的非负典型度权重（`typicality_weight`，典型值如 `0.65 / 0.25 / 0.10`，不要求严格校准为概率，脚本会自动归一化）。

### 分支 A：Theme Branch（主题 5 属性捆绑包）

为防止颜色、字体和圆角随机乱配打架，每个候选主题必须一次性打包锁定以下 **5 个联动属性**（忠实还原论文 Theme Branch）：

1. `seed_color`：核心主色 Hex（配合背景/表面色说明，确保整体色板协调）。
2. `mode`：`light` 或 `dark`。
3. `headline_font`：标题字体栈（中文页面必须给出真实可用、有明显气质区别的中英文字体栈，如衬线宋体/明朝 vs 现代无衬线 vs 几何/等宽混排，不能只写一个系统不支持的英文字体名）。
4. `body_font`：正文字体栈（保证长文与说明文案清晰易读）。
5. `corner_radius_level`：圆角档位，仅取 `1`（锐利硬朗，0–4px）、`2`（克制均衡，8–12px）、`3`（柔和圆润，16–24px）。

**差异底线**：3 档候选之间必须在明暗模式、主色色相、字体气质、圆角档位上形成肉眼可辨的真实区分，严禁给出“同一套白底蓝字卡片换三个相近色号”的假发散。

### 分支 B：Visual Branch（首屏主视觉 / 配图 / 交互舞台方向）

论文实测表明，**主题决定整体视觉辨识度，而主视觉/配图方向对观感好坏的影响极大**。单独为页面最核心的视觉锚点（首屏主视觉、产品演示舞台、配图或插画语言）提出 3 档方向：

1. `subject_and_staging`：核心视觉主体或交互演示舞台（如果是纯前端交互产品官网，这里定义首屏及核心互动片段的视觉隐喻与呈现方式；如果涉及生图，直接写完整的文生图提示词）。
2. `composition`：首屏构图、视觉重心与留白节奏。
3. `lighting_and_texture`：光线、材质、表面质感与动效克制程度。

### 阶段一输出要求

在当前工作目录下创建 `.creative-exploration/candidates.json`，严格按如下 JSON 结构写入（不要漏掉字段）：

```json
{
  "brief_summary": "一句话概括本次页面需求",
  "theme_options": [
    {
      "tier": "Safe",
      "typicality_weight": 0.65,
      "concept": "简短概念名",
      "seed_color": "#2F5D50",
      "palette_notes": "背景、文字与强调色的搭配关系",
      "mode": "light",
      "headline_font": "'PingFang SC', 'Helvetica Neue', sans-serif",
      "body_font": "'PingFang SC', 'Noto Sans SC', sans-serif",
      "corner_radius_level": 2,
      "rationale": "为什么这套稳妥方案贴合产品且自洽"
    },
    {
      "tier": "Premium",
      "typicality_weight": 0.25,
      "concept": "...",
      "seed_color": "...",
      "palette_notes": "...",
      "mode": "...",
      "headline_font": "...",
      "body_font": "...",
      "corner_radius_level": 1,
      "rationale": "..."
    },
    {
      "tier": "Experimental",
      "typicality_weight": 0.10,
      "concept": "...",
      "seed_color": "...",
      "palette_notes": "...",
      "mode": "...",
      "headline_font": "...",
      "body_font": "...",
      "corner_radius_level": 3,
      "rationale": "..."
    }
  ],
  "visual_options": [
    {
      "tier": "Safe",
      "typicality_weight": 0.65,
      "subject_and_staging": "...",
      "composition": "...",
      "lighting_and_texture": "...",
      "rationale": "..."
    },
    {
      "tier": "Premium",
      "typicality_weight": 0.25,
      "subject_and_staging": "...",
      "composition": "...",
      "lighting_and_texture": "...",
      "rationale": "..."
    },
    {
      "tier": "Experimental",
      "typicality_weight": 0.10,
      "subject_and_staging": "...",
      "composition": "...",
      "lighting_and_texture": "...",
      "rationale": "..."
    }
  ]
}
```

---

## 阶段二：外部温度抽签（External Temperature Selection）

**严禁由模型自己在脑子里“假装随机选一个”**（大模型自己挑时大概率会退回 Safe 档）。必须调用本 Skill 自带的外部 Python 采样脚本完成选择：

```bash
python3 "<SKILL_DIR>/scripts/sample_direction.py" \
  --input ".creative-exploration/candidates.json" \
  --output ".creative-exploration/selected.json" \
  --theme-temp 2.0 \
  --visual-temp 1.0
```

### 参数说明（源自论文实测规律）

- `--theme-temp`（默认 `2.0`）：主题分支温度 $\tau_{\text{theme}}$。论文离线实验显示，主题在 $\tau = 2.0$ 时能拉高覆盖率并取得最佳偏好表现；调到 `5.0` 反而会因过度强推冷门而拉低观感。
- `--visual-temp`（默认 `1.0`）：视觉/配图分支温度 $\tau_{\text{visual}}$。论文显示视觉素材偏保守时更讨喜（$\tau = 1.0$ 胜负比最高，超过 `1.5` 容易失控）。
- **人工指定模式（日常干活可选）**：如果用户明确想亲自从 3 档里拍板，或你在对照测试中需要强行分别跑 `Safe` / `Premium` / `Experimental`，可以传 `--pick-theme Premium --pick-visual Safe` 直接锁定，跳过随机抽签。
- **可复现种子（可选）**：传 `--seed 42` 可固定抽签结果；做多次重复实验看发散度时**不要**传固定 seed。

脚本会按论文公式计算选择概率并落盘到 `.creative-exploration/selected.json`：

$$q_k(\tau) = \frac{\hat{p}_k^{1/\tau}}{\sum_j \hat{p}_j^{1/\tau}}$$

---

## 阶段三：按锁定规范忠实实现（Downstream Implementation）

读取 `.creative-exploration/selected.json`，将抽中的 `theme_selection.chosen` 与 `visual_selection.chosen` 作为**硬约束**写入代码，并与用户的原始产品需求一起实现完整页面：

1. **主题 5 属性硬落地**：把 `seed_color`、`mode`、`headline_font`、`body_font`、`corner_radius_level`（`1` → `2px–4px`、`2` → `8px–12px`、`3` → `16px–24px`）明确写进 CSS Custom Properties / Design Tokens，贯穿全站组件，不要写到一半偷偷退回默认 Safe 风格。
2. **视觉方向落到实处**：按 `visual_selection.chosen` 构建首屏视觉重心、产品互动演示舞台与整体材质细节；若涉及图片生成，直接使用其中的视觉描述。
3. **绝不为了“有创意”牺牲功能与可读性**：
   - 用户的全部内容要点、文案语气、互动演示功能、对比度与可访问性必须完整兑现；
   - 即使抽中 `Experimental`，也必须是**可用、克制、信息层级清晰、符合产品定位的实验性**，而不是堆砌花哨特效把页面搞乱。
4. **交付回执**：页面完成后，在最终回复中简短附上一份回执（本次抽中的 Theme 档位 + 5 个实际落地的 Token + Visual 档位 + `selected.json` 路径），方便记录与对照复盘。
