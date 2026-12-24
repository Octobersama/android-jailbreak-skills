# ADB、设备画像、内核文件与 GKI 分类

## ADB 前置

1. 检测 `adb` 是否存在，以及 `adb devices -l` 是否能看到设备。
2. 缺少 ADB 时，说明将使用的官方 Android SDK Platform-Tools 来源和改动，使用询问工具取得允许后再安装或修改 `PATH`；完成后重新检测。
3. 有设备但显示 `unauthorized` 时，引导用户开启 USB 调试并确认设备上的授权提示；不能用未授权设备继续。
4. 有多台设备时，使用询问工具让用户选择目标；后续命令都带 `-s <serial>`。不要在提交文档记录完整序列号。
5. 先做只读检查，不把安装或连接操作当作已同意高风险测试。

## 只读设备画像

在已确认的目标设备上采集以下信息，并在 `docs/device-profile.md` 记录值、来源命令和限制：

```sh
adb -s <serial> shell getprop ro.product.manufacturer
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell getprop ro.build.fingerprint
adb -s <serial> shell getprop ro.build.version.release
adb -s <serial> shell getprop ro.build.version.sdk
adb -s <serial> shell getprop ro.build.version.security_patch
adb -s <serial> shell uname -r
adb -s <serial> shell uname -a
adb -s <serial> shell cat /proc/version
adb -s <serial> shell getenforce
adb -s <serial> shell which su || true
```

如果可读，再记录内核配置、BTF、`/proc/slabinfo`、设备功能节点等与候选 CVE 有关的只读事实。读取失败时记录失败原因，不臆测值。采集内容只限设备与内核研究和当前 CVE 所需信息。

## 内核文件获取

1. 用户主动提供与设备构建匹配的内核源码或包含内核的二进制文件（ROM 包和镜像均可）时，先核验版本、构建标识和来源，再用于静态分析。
2. 用户未主动提供时，优先用设备画像中的型号、构建号、指纹、内核 release、内核 banner 等信息联网搜索官方厂商源码、官方仓库、OTA 或镜像；不要先为“能否提供本地文件”单独询问用户。
3. 下载前确认来源、版本匹配和可用性；记录来源链接、版本、发布时间、哈希或校验结果。下载文件放入 `artifacts/`，不入库。
4. 只有联网搜索无法定位匹配来源、版本/构建无法确认或需要用户本地材料时，才通过询问工具请用户提供线索或文件。
5. 文件只用于静态/逆向分析；禁止为取证或分析而刷写分区。保持硬边界。

## GKI 分类

GKI 分类取四个值：`GKI2.0`、`GKI1.0`、`non-GKI`、`不确定`。

1. **版本号初判**：先根据 Android release、内核版本和构建字符串做初步判断。
2. **静态确认**：检查匹配内核源码、配置、构建元数据或匹配内核文件中的信息。
3. **动态确认**：使用已授权的只读设备信息（`uname`、`/proc/version`、可读配置/BTF/符号等）交叉确认。
4. **记录**：在 `docs/device-profile.md` 写明分类、证据和仍不确定的地方。`不确定` 只在无法判断时使用，并写明原因。

完成分类后做一次**现成实现检查**：按需读取内置 `poc-library` 知识包并基于公开资料查看是否存在当前机型或内核的可用已适配项目。存在时告知用户并优先建议普通用户使用它；记录建议，但不要强制，用户仍可选择独立路线。内置 `cve-catalog` 在取得设备画像、匹配内核文件和 GKI 分类等设备事实后按需读取，用于核对相关 CVE 线索；具体 CVE 知识包留到 `cve-catalog` 匹配之后按其对应关系读取。
