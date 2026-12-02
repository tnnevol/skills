# Generation Info

skills/fnnas-docs 的参考文件来自飞牛应用开放平台在线文档（非 git 仓库，
无公开 GitHub 镜像，探测 fnnas-developer 下多个候选仓库均不存在），
通过 llms.txt 协议抓取，已由技能自带脚本自动同步。

- **Source（国内版，主源）:** <https://developer.fnnas.com/llms.txt>（索引）/ `llms-full.txt`（正文）
- **Source（境外版，补差源）:** <https://developer.fygonas.com/llms.txt> / `llms-full.txt`
- **Skill version:** `1.2.0`
- **Synced:** 2026-10-19（主源抓取时间以 references/update-log.md 为准）
- **补差同步:** 2026-12-02

## 双源说明

飞牛有两套面向不同区域的开发者文档，功能能力相同但章节有取舍：

| | 国内版 `developer.fnnas.com` | 境外版 `developer.fygonas.com` |
| --- | --- | --- |
| 语言 | 仅中文 | 英语 + `/cn/` + `/ja/` |
| 篇数 | 34 篇 | 35 篇 |
| 独有 | `update-log`（完整更新日志） | `core-concepts/i18n`（国际化） |

`references/` 以**国内版为主源**（脚本自动抓取），境外版只用于补齐国内版缺失的章节。
当前从境外版补入的只有 `references/core-concepts/i18n.md` 一篇。

### 为什么 i18n 页要手工维护

境外站的 `llms-full.txt` 在 `/cn/`、`/ja/` 路径下返回的**始终是英文内容**，
且没有任何 raw markdown 端点（`.md`、`?raw` 均返回 HTML 页面）。
因此无法用脚本直接抓到该页的中文正文，改为从
`https://developer.fygonas.com/cn/docs/core-concepts/i18n` 的渲染结果人工转换。
文件 frontmatter 的 `source` 指向该 `/cn/` 地址以便溯源。

`scripts/fetch-docs.py` 只写不删（无 `rmtree`/`unlink`），所以手工文件在重新同步后不会被清除。

## 同步方式

上游不是 git 仓库，无法用 submodule 锁定快照，改用技能自带抓取脚本：

```bash
cd skills/fnnas-docs && python3 scripts/fetch-docs.py
```

- 脚本从 llms-full.txt 解析每篇文档（含 `Source:` 行溯源 URL）并落到 `references/`。
- 每篇参考文件开头保留 `Source: https://developer.fnnas.com/...`，即逐文件溯源。
- 同步后如版本相关表述（API 字段、模板结构）有变，人工核对
  `SKILL.md` 的「创建与生命周期约束」是否需要跟随调整。

### 手工补丁层（EXTRA_SECTIONS）

`scripts/fetch-docs.py` 会整文件覆盖 `references/` 下的国内版文档。为让「上游没写、
但实测或境外版才有的内容」在重复同步后不丢失，脚本内置 `EXTRA_SECTIONS` 字典：
键是参考文件相对路径，值是待追加的 Markdown 片段列表，每次写入正文后自动追加到文件末尾。

当前登记的补丁：

| 文件 | 内容 |
| --- | --- |
| `references/cli/fnpack.md` | 国际化校验规则、打包签名（`cert`/`--nosign`）、fnpack 与 fygopack 跨版本兼容 |
| `references/api/authorization/user-access.md` | `pickFile` 保留兼容但不自动授权 |
| `references/core-concepts/framework.md` | `i18n/` 目录说明 |
| `references/update-log.md` | 本页口径说明（境外版无更新日志） |

改这些内容请改脚本里的 `EXTRA_SECTIONS`，不要直接编辑参考文件——下次同步会被还原。
脚本行为已验证幂等：连续两次同步产物 sha256 一致。

`references/core-concepts/i18n.md` 是境外版独有页面，不在抓取清单内，脚本只写不删，
因此可以独立存在，无需纳入补丁层。它的 frontmatter `source` 指向
`https://developer.fygonas.com/cn/docs/core-concepts/i18n` 以便溯源。

## 人工补充内容清单

| 位置 | 内容 | 依据 |
| --- | --- | --- |
| `SKILL.md` 创建与生命周期约束 | 目录删除边界、禁止删除框架环境变量目录 | 社区实践，`1.1.4` 起 |
| `SKILL.md` 国际化约束 | 国内版无国际化、`en-US` 强制、占位符坑 | 双源对照 + 实测 |
| `SKILL.md` 打包工具约束 | `fnpack` 与 `fygopack` 等价、默认强制签名 | 实测二进制 |
| `SKILL.md` 国内版与境外版差异 | 双源总览与已知文档缺陷 | 双源对照 |
| `references/cli/fnpack.md` | 国际化校验、打包签名、跨版本兼容 | 实测 `1.3.3` 二进制 |
| `references/update-log.md` | 本页口径说明 | 双源对照 |
| `references/api/authorization/user-access.md` | `pickFile` 兼容但不会自动授权 | 境外版补入 |
| `references/core-concepts/framework.md` | `i18n/` 目录说明 | 境外版补入 |
| `references/core-concepts/i18n.md` | 整页（境外版独有章节） | 境外版 `/cn/` 页面转写 |

## 实测记录（打包工具）

2026-12-02 下载两边 `1.3.3` macOS ARM64 二进制实测：

- `fnpack` 与 `fygopack` 同版本、同子命令（`build`/`create`/`cert`），仅品牌字符串不同。
- 交叉构建均成功：国内 `fnpack build --nosign` 可打包 `fygopack create` 生成的境外模板项目
  （含 `i18n/` 与占位符 `manifest`），产物内 `i18n/` 完整保留；反向亦然。
- `i18n/` 存在但缺 `en-US`/`en` → 构建失败：`The i18n directory must contain en or en-US file.`
- `i18n/` 含 `en`（无 `en-US`）→ 构建成功，两者任一即可。
- `en` 与 `en-US` 同时存在 → 构建成功，两个文件都打进 `.fpk`。
- `i18n/` 不存在而 `manifest` 用 `${common.*}` 占位符 → 构建成功但占位符原样保留（不会替换）。
- **占位符引用不存在的 key → 构建成功且不报错**（静默故障，运行时显示 `${...}` 字面量）。
- 占位符**不在打包时展开**：`.fpk` 内 `manifest` 保存的仍是 `${common.display_name}` 原文。
- `desc` 为空 → 失败：`100210 | manifest invalid: desc can not be empty`。
- **品牌字眼不校验**：`manifest` 写入 `desc=飞牛 fnOS 应用` 仍构建成功，`fnpack`/`fygopack` 均无拦截。
- 无证书时 `build` 失败：`Developer certificate is not configured.`；`--nosign` 可绕过，
  但输出 `WARNING: Building an unsigned package for local debugging. Do not distribute or publish this package.`
- `cert` 子命令：`status`、`import -key <key> -crt <crt>`、`import -crt <crt>`。
- 证书校验：`openssl req -x509` 自签证书被拒绝（`Invalid certificate.`），需官方签发；
  首次 `cert import` 必须同时给 `-key` 与 `-crt`，否则报
  `stored signing credentials are incomplete; import both key and certificate`。
  二进制内错误串还包括 `private key must be RSA`、`Certificate is not valid for app signing.`、
  `certificate is expired`、`certificate is not yet valid`。
- 二进制内嵌 `Mainland/` 与 `International/` 两套模板（各含 native/docker × 有无 UI 共 4 个），
  两个二进制都带，`create` 无地区参数，模板选择由外部决定。

## 境外版（Fygo）发布要求

面向 Fygo OS 发布的应用需满足（详见 `SKILL.md` 的「境外版（Fygo）应用规范」）：

1. 必须有 `i18n/en-US`，作为默认与回退语言，内容为完整英文。
2. 应用内界面默认英文。
3. 不得出现 `飞牛`、`fnOS`、`fnnas` 品牌字眼，统一用 `Fygo` / `Fygo OS`。

其中 1 由工具强制，2、3 **工具不校验**，需人工检查或 CI grep 断言。
`SKILL.md` 与 `references/core-concepts/i18n.md` 均附了可直接复用的 grep 检查命令。

## 已知文档缺陷

境外版英文与日文页面把后端平台配置 API 写作 `trim.system.platformConfig`，
而前端 SDK 方法为 `getPlatformConfig`，境外版自己的 `/cn/` 与国内版均写作
`trim.system.getPlatformConfig`。该分歧已在 `SKILL.md`「国内版与境外版差异」标注，
代码建议按国内版口径。

## 语言范围

国内版上游仅中文；境外版 i18n 章节已转写为中文。技能整体仍为简体中文，
不引入英文原文，避免与「仅维护简体中文」的既有约定冲突。
