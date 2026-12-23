# 第三方许可声明

## Matt Pocock 的工程技能配置模板

本项目按 [Hippocratic License 3.0（`HL3-LAW-MEDIA-MIL-SV`）](../LICENSE) 分发下列文件的完整改写版。表中模板均来自 [mattpocock/skills 1.3.2](https://github.com/mattpocock/skills/tree/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/setup-matt-pocock-skills)。

| 本项目文件 | 上游模板 | 改写范围 |
| --- | --- | --- |
| [AGENTS.md](../AGENTS.md) | `SKILL.md` 中的配置区块 | 仅 `Agent skills` 一节沿用模板。技能开发和第三方材料规则由本项目新增。 |
| [docs/agents/issue-tracker.md](agents/issue-tracker.md) | `issue-tracker-local.md` | 将本地工单、编号和任务依赖流程改写为中文项目约定。 |
| [docs/agents/triage-labels.md](agents/triage-labels.md) | `triage-labels.md` | 沿用五个分流角色和默认标签，改写角色说明及本地状态记录方式。 |
| [docs/agents/domain.md](agents/domain.md) | `domain.md` | 选取单一上下文布局，改写术语表和架构决策记录的使用规则。 |

[上游 MIT 许可](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/LICENSE)允许修改、合并、分发和再许可。接收者对上游内容享有的 MIT 权利继续有效。该授权不涵盖本项目新增的表达。

技能目录不包含上述 Matt Pocock 模板改写；每个技能目录随包附带项目 [LICENSE](../LICENSE) 和 `NOTICE` 文件（由 `scripts/render_cve_skills.py` 同步），独立安装时保留这两个文件。若未来将第三方材料引入技能目录，先按具体文件和分发方式核对许可并补充随包声明。

分发上述完整改写版或其衍生作品时，按项目许可第 5 节（含第 5.2 节对修改/衍生作品再分发的要求）随附项目许可和版权声明，显著标明修改，并保留下列上游版权及许可声明。单独分发上游模板的副本或实质性部分时，也须保留下列声明。

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Android Jailbreak Skills logo

- 文件：[assets/logo.svg](../assets/logo.svg)（原样保留）与 [assets/logo.png](../assets/logo.png)（由 SVG 渲染的圆形透明版本）。
- Google Material Symbols 来源：[Google Material Symbols Rounded](https://github.com/google/material-design-icons/tree/master/symbols/web) 的 `adb`、`tag` 图标；本项目对图形进行组合、缩放和配色调整，并生成圆形 PNG 裁切版本。原 SVG 未修改。
- Material Symbols 许可：以 [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) 提供，完整许可文本保留在 `assets/logo.svg` 的 `<metadata>` 中。
- Android robot：图形由 Google 创作并按 [Creative Commons 3.0 Attribution License](https://creativecommons.org/licenses/by/3.0/) 共享/使用；相关署名与许可文本保留在 `assets/logo.svg` 的 `<metadata>` 中。
- 再分发 logo 时请保留本声明及 `assets/logo.svg` 内的许可文本。
