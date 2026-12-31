# Stitch UI 创意探索

PlugMate Skill · v1.0.1 · [技能入口](SKILL.md) · [安装包](stitch-creative-exploration.zip) · [校验值](SHA256SUMS)

在写页面代码前，分别探索三套主题与三套主视觉方向。可以让 Python 脚本按权重抽取，也可以自己指定组合。

解压后把 `stitch-creative-exploration` 目录放入目标项目的 `.agents/skills/`。脚本使用 Python 3 标准库。另开会话调用示例。

    $stitch-creative-exploration 为独立书店设计一个活动首页，主题选 Premium，主视觉选 Experimental。

在 `.creative-exploration/selected.json` 中，`theme_selection.chosen` 是选中的主题，`visual_selection.chosen` 是选中的主视觉方向。

安装包仅包含 `SKILL.md` 与 `scripts/sample_direction.py`。
