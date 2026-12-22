# 设备工作区约定

每个目标设备及其构建使用单独的设备工作区，和本技能源码仓库分离。用户提供路径时使用该路径；未提供时先用询问工具询问。不要自动把工作区创建在技能仓库内。

## 初始化

- 如果目录不存在，创建并运行 `git init`（除非用户另有版本控制安排）；不要自动配置远端。
- 创建以下骨架，只创建当前需要的文件也可以：

```text
<device-workspace>/
├── AGENTS.md
├── README.md
├── .gitignore
├── docs/
│   ├── status.md
│   ├── device-profile.md
│   ├── cve-candidates.md
│   ├── research-log.md
│   └── report.md
├── evidence/
├── scripts/
├── profiles/
├── references/    # 默认忽略：下载的公开 PoC、源码快照
└── artifacts/     # 默认忽略：OTA、镜像、大日志、构建产物
```

`.gitignore` 至少包含：

```gitignore
artifacts/
references/
```

## 跟踪和隐私

- 跟踪 `AGENTS.md`、`README.md`、`docs/`、人工筛选后的 `evidence/`、`scripts/`、`profiles/`。
- `artifacts/`、`references/`、原始镜像、大日志和构建产物默认不跟踪。
- 设备序列号只用于本地 ADB 命令和未跟踪的运行时信息；文档、提交和报告中不写完整序列号，必要时脱敏。
- 不把用户个人数据、凭据或与设备无关的日志写进工作区。
- `docs/research-log.md` 记录每次假设、修改/命令、预期、实际证据、失败含义和下一步；单文件尽量不超过 1000 行。超出时先压缩旧条目，压缩困难再按时间或路线拆分为第二个文件，保留已有证据链接。

## 工作区 AGENTS.md

每个工作区应有简短的 `AGENTS.md`，包含：目标设备画像链接、硬边界、状态文件链接、当前阶段和当前路线模式。不要直接复制整份技能说明。

```md
# Device Workspace

- Target profile: docs/device-profile.md
- State: docs/status.md
- Hard limits: no flashing, no bootloader unlock, no persistent system changes.
```

## 文件和证据

- `docs/device-profile.md`：设备画像和来源。
- `docs/cve-candidates.md`：目标筛选依据、排除/待补证/备选记录、候选短名单及来源、适用线索、核实状态。
- `docs/research-log.md`：研究/测试循环记录。
- `docs/report.md`：最终结果、证据、清理和恢复记录。
- `evidence/`：人工筛选的证据和日志摘录；原始大日志放 `artifacts/`。
- `scripts/`、`profiles/`：工作区专用脚本和设备 profile；设备专用常量只用于已适配项目路线，独立路线不得使用。
