# 技能源码与协作约定

本仓库只对外提供一个可安装技能：`skills/android-jailbreak/SKILL.md`。`skills/android-jailbreak/` 内的只读知识包是随主技能一起分发的内置资源，不是独立技能，也不单独安装。

## 目录布局

```text
skills/
├── README.md
└── android-jailbreak/                  # 唯一顶层技能目录
    ├── SKILL.md                        # 唯一技能入口与元数据
    ├── LICENSE
    ├── NOTICE
    └── references/                     # 主工作流阶段与规则参考
        ├── safety.md
        ├── state-machine.md
        ├── workspace.md
        └── knowledge/                  # 随主技能分发的只读知识资源
            ├── poc-library/            # PoC/项目索引知识包
            │   ├── GUIDE.md
            │   ├── LICENSE
            │   ├── NOTICE
            │   └── references/
            ├── cve-catalog/            # CVE 种子目录知识包
            │   ├── GUIDE.md
            │   ├── LICENSE
            │   ├── NOTICE
            │   └── references/
            └── cve-<年份>-<编号>/       # 按 CVE 组织的只读知识包
                ├── GUIDE.md
                ├── LICENSE
                ├── NOTICE
                └── references/
```

- 整个仓库的 `skills/` 下只有一个 `SKILL.md`，即 `skills/android-jailbreak/SKILL.md`。内置知识包入口统一使用普通 Markdown 文档 `GUIDE.md`，不包含 `SKILL.md`，也不使用 YAML 技能元数据。
- 主技能目录和每个内置知识包目录都保留 `LICENSE` 与 `NOTICE`。各知识包内的 `references/` 路径相对于该包目录解析；跨包引用使用 `../<同级知识包>/GUIDE.md` 等不越出 `android-jailbreak/` 目录的相对路径。
- 内置知识包由主工作流用普通文件读取，不使用客户端的 `/skill:`、`Skill` 工具或技能名称自动选择；它们不注册为顶层技能，也不出现在技能选择器中。

## 谁在什么时候使用

| 角色 | 触发或读取时机 | 交付内容 |
| --- | --- | --- |
| 工作流入口（`android-jailbreak`） | 用户点名或请求与工作流目标相符 | 确认目标和输入，选择当前分支，按当前阶段读取所需知识资源，核验并交付最终结果 |
| 内置知识资源（`poc-library`） | 现成实现检查、候选筛选或核对公开 PoC 线索时按需读取 | 返回公开仓库链接、版本、许可、验证状态和待核实项 |
| 内置知识资源（`cve-catalog`） | 取得设备画像和内核事实后，进入候选筛选或研究时按需读取 | 按设备事实筛选有来源的 CVE 条目，返回对应知识包路径和未知项 |
| 内置 CVE 知识包（`cve-*`） | 仅为 `cve-catalog` 匹配后的短名单或重点候选读取 | 返回单个 CVE 的机制、适用条件、证据限制、项目线索与待验证项 |

主工作流按当前阶段和任务需要读取知识资源，**不在启动时无条件加载全部索引或知识包**：

1. 需要核对现成适配项目、公开 PoC 或项目版本/许可时，读取 `references/knowledge/poc-library/GUIDE.md` 及其所需参考条目。它只作只读资料索引，不判断目标适用性，也不在风险确认或设备画像前执行设备操作。
2. 取得设备画像与内核事实（型号/构建、内核 release、GKI 分类、配置与补丁证据）后，再读取 `references/knowledge/cve-catalog/GUIDE.md`，按其指引用目标事实筛选 `references/catalog.md` 的相关条目；不遍历完整目录，不把目录级别当成目标优先级。
3. 只根据 `cve-catalog` 的对应关系，为短名单或重点候选中属于内置覆盖范围的条目读取 `references/knowledge/cve-<编号>/GUIDE.md` 及其参考文件；没有内置知识包的条目用 `poc-library` 与公开来源核实，不编造目录。不要从 `poc-library` 直接跳到具体 CVE 知识包，也不要批量展开无关知识包。
4. 预期知识包意外缺失时，说明主工作流包不完整，记录缺口并继续使用现有资料与公开来源核实，不要求用户单独安装知识包。上下文压缩或跨会话恢复后，按当前阶段重新读取所需 `GUIDE.md`。

CVE 知识包与 `poc-library`、`cve-catalog` 都是只读知识辅助：只返回机制、适用条件、证据来源、限制和验证建议，不写设备工作区状态、候选表或研究日志，不自行执行设备测试、清理或最终验收。`docs/status.md` 或工作区文件不能单独证明所有权、授权或风险确认。

## 资源路径与工具边界

- **主技能路径基准**：`skills/android-jailbreak/SKILL.md` 中 `references/...`、`scripts/...`、`assets/...` 等路径以 `SKILL.md` 所在目录为基准。例如 `references/knowledge/poc-library/GUIDE.md`。
- **知识包路径基准**：每个知识包 `GUIDE.md` 中的 `references/...` 以该 `GUIDE.md` 所在目录为基准；跨包引用用 `../poc-library/GUIDE.md` 等相对路径。所有内部引用必须留在 `android-jailbreak/` 技能目录内。
- 不使用客户端专有的技能 URI、隐藏字段或跨技能调用协议来访问内置知识资源。不同客户端的安装和发现差异见[客户端适配与验收](../docs/skill-clients.md)。
- 重复且结果可确定的操作可放进所属技能或知识包的 `scripts/`，交付时要复制或填充的素材可放进 `assets/`。有实际内容时再建目录；所有内部链接与资源路径由 `scripts/check_repo.py` 检查边界。
- 不将外部知识内容、第三方代码或可执行利用程序直接复制进技能包；`GUIDE.md` 是导航和核查指引，详细条目保留在各自 `references/` 中，按需读取。

## 安装与分发

### 推荐：Skills CLI

[Skills CLI](https://github.com/vercel-labs/skills) 可以从 GitHub 发现并安装本仓库的顶层技能（需要 Node.js 22.20+）：

```bash
# 查看仓库可发现的技能：只应列出 android-jailbreak
npx skills add Octobersama/android-jailbreak-skills --list

# 安装唯一主技能（自动随包带上所有 references/knowledge 资源）
npx skills add Octobersama/android-jailbreak-skills --skill android-jailbreak
```

`skills` CLI 安装时完整复制或链接整个 `android-jailbreak/` 目录，因此 `SKILL.md`、`references/`（含 `references/knowledge/`）、`LICENSE` 和 `NOTICE` 会随包到达客户端。当前上游 CLI 的默认顶层发现不会把内部目录当作技能；本仓库还确保内部没有 `SKILL.md`，因此不依赖某个 CLI 版本的停止递归细节，即使用 `--full-depth` 或递归扫描 `SKILL.md` 的工具也不会把知识包识别成技能。不要把某一版本的发现器行为当成 Agent Skills 开放规范保证。

### 手动安装与其他符合规范的安装方式

不依赖 Skills CLI 的客户端或环境，可以按 [Agent Skills 开放规范](https://agentskills.io/specification.md) 手动安装，或使用其他遵循该规范的安装器：

1. 将完整的 `skills/android-jailbreak/` 目录复制到目标客户端的技能目录（例如客户端文档要求的 `.agents/skills/android-jailbreak` 或 `.claude/skills/android-jailbreak`），不要只复制 `SKILL.md`。
2. 保留目录内的 `references/`、`references/knowledge/`、`LICENSE`、`NOTICE` 以及各知识包的 `LICENSE`/`NOTICE`，保持相对路径不变。
3. 不要把 `references/knowledge/` 下的 `poc-library`、`cve-catalog` 或任何 `cve-*` 目录单独复制为顶层技能，也不要修改或删除内部的 `GUIDE.md`。
4. 使用客户端自身的技能发现机制验证 `android-jailbreak` 可发现；从其他工作目录发起任务时验证技能内相对路径资源可读。

不同客户端对技能根目录和发现范围不同，安装位置与验收步骤见[客户端适配与验收](../docs/skill-clients.md)。仓库不提供复制不可执行知识资源的其他分发捷径；分发时保留完整技能目录与许可证声明即可。

## 开发、生成与验证

- 修改技能、知识资源、文档或分发规则后运行：

  ```bash
  python scripts/check_repo.py
  python -m unittest discover -s tests -v
  ```

- `scripts/check_repo.py` 解析 `skills/android-jailbreak/references/knowledge/cve-catalog/references/catalog.md` 的覆盖规则（一级、二级全部条目及所有 `CVE-2026-*` 条目），校验知识包覆盖范围、缺失包、重复 CVE/目录标识、非法目录名、`GUIDE.md` 必需文件、许可证、链接和资源路径越界；它不把包数量写死成某个固定数字。
- 修改 CVE 知识包的标题、用途、流程或项目资料后运行 `python3 scripts/render_cve_skills.py --write` 同步公共段落及包内 `LICENSE`/`NOTICE`；提交前运行 `python3 scripts/render_cve_skills.py --check` 或 `python3 scripts/check_repo.py` 检测漂移。`render_cve_skills.py` 只生成共享模板与包元数据，不覆盖各包独有的流程与项目条目。
- 仓库整体分发同时保留[项目许可](../LICENSE)、[项目署名](../README.md#许可)和[第三方声明](../docs/third-party-notices.md)。发布前按[评估约定](../evals/README.md)验证入口选择、知识资源按需读取、停止条件和交付结果；从 v0.1.x 迁移见[旧版本迁移说明](../docs/migration-v0.2.md)。
