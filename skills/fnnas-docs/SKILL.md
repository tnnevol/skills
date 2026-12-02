---
name: fnnas-docs
displayName: fnnas-docs
slug: fnnas-docs
description: 飞牛 fnOS 应用开发文档 - 快速开始、开发指南、开放 API、CLI 工具参考、应用案例和更新日志。当用户询问飞牛应用开发、开放 API、JS SDK、文件授权、Manifest 配置、应用权限或 Docker 构建等问题时使用此技能。含国内版与境外版（Fygo OS）差异说明、国际化（仅境外版）与 fnpack 打包签名规则。
metadata:
  author: Tnnevol
  version: "1.2.0"
---

# SKILL: fnnas-docs (飞牛应用开发文档)

飞牛 fnOS 应用开发完整文档索引。基于飞牛应用开放平台的 [文档索引](https://developer.fnnas.com/llms.txt) 和 [完整文档](https://developer.fnnas.com/llms-full.txt) 整理；国际化章节来自境外版 [Fygo OS 开发者平台](https://developer.fygonas.com/llms.txt)。

## Quick Start

```bash
# 文档来源（国内版）
https://developer.fnnas.com/llms.txt
https://developer.fnnas.com/llms-full.txt

# 文档来源（境外版，仅用于补齐国内版缺失章节）
https://developer.fygonas.com/llms.txt
https://developer.fygonas.com/llms-full.txt

# 技能目录
skills/fnnas-docs/

# 更新文档（如需同步最新内容）
 cd skills/fnnas-docs && python3 scripts/fetch-docs.py
```

## 使用场景

- 用户询问飞牛应用开发相关问题
- 需要查阅 fnOS 开发文档
- 了解应用打包、上架流程
- 配置 Manifest、环境变量、应用权限
- 构建 Native/Docker 应用
- 了解文档更新记录

## 创建与生命周期约束

- **创建应用模板**：用户要求创建原生应用时，使用 `fnpack create <app-name>`，不要添加 `--template` 参数；用户要求创建 Docker 应用时，必须使用 `fnpack create <app-name> --template docker`。
- **保护模板结构**：创建应用后，不允许删除模板提供的文件或目录，只能在基础模板上修改内容，或新增必要的文件和目录。
- **安装回调阶段**：只有执行 `cmd/install_callback` 阶段时，飞牛框架提供的环境变量目录才会生成；该阶段也是应用正式安装阶段。涉及安装目录、框架环境变量或安装后初始化的逻辑，应放在此阶段处理。
- **`cmd/main` 进程检测**：`cmd/main` 是框架用于管理应用运行状态的守护进程入口。应用可以使用非守护进程方式启动，框架会周期性探测进程的 PID 状态，具体实现可参考基础框架示例。若应用自身内置守护进程，可以不使用模板提供的 PID 文件进行探测，改为检测应用提供的 `status` 结果或实际 PID。
- **生命周期日志**：生命周期脚本不要单独维护日志文件，优先直接输出标准输出和标准错误；飞牛框架提供安装流程日志收集工具，直接输出便于统一收集和排查。
- **目录删除边界**：开发程序（生命周期脚本、服务代码、清理任务等）时，只允许删除应用自己创建的目录，例如应用在 `TRIM_PKGVAR` 下自建的子目录、缓存目录或临时工作目录。
- **禁止删除框架环境变量目录**：不允许删除环境变量指向的框架目录（`TRIM_APPDEST`、`TRIM_PKGETC`、`TRIM_PKGVAR`、`TRIM_PKGHOME`、`TRIM_PKGMETA`、`TRIM_PKGTMP` 等）及其内容。这些目录由飞牛应用框架统一创建、迁移和回收，应交由框架自行处理；应用只清理自己创建的文件和子目录。
  - 卸载时如需保留或清理用户数据，应通过 `wizard/uninstall` 收集用户选择，只对自己创建的数据目录执行删除，不要直接 `rm -rf` 框架目录。

## 国际化约束

- **国内版没有国际化**：`developer.fnnas.com` 只有中文单语文档，没有 `i18n` 章节，也没有多语言站点（`/en/` 只是 SPA 兜底页，内容仍是中文，`lang="zh-CN"`）。**不要向用户声称国内版支持或需要 `i18n/` 目录**。国内版应用面向中文用户，`manifest` 直接写 `display_name`、`desc` 字面值即可。
- **国际化只存在于境外版**：`i18n/` 目录、`${section.key}` 占位符、`en-US` 必需等规则来自 `developer.fygonas.com`，详见 [i18n.md](references/core-concepts/i18n.md)。只有当用户明确要求多语言/海外发布时才引入。
- **`i18n/` 一旦存在就必须有 `en-US`**：打包工具强制校验，缺少时报 `The i18n directory must contain en or en-US file.` 并构建失败。没有多语言需求就不要创建该目录。
- **占位符不会被静默替换**：`i18n/` 不存在但 `manifest` 写了 `${common.display_name}`，构建仍然成功，占位符会原样打进 `.fpk`，运行时显示为字面量。这是易踩的坑。
- **多语言内容要成组**：`zh-CN`、`ja-JP` 必须与 `en-US` 拥有完全相同的 section 和 key。

## 境外版（Fygo）应用规范

面向 Fygo OS 发布的应用必须遵守下面两条。**注意区分性质**：第 1 条是工具/文档层面的硬约束，第 2 条是品牌合规要求（工具不校验，靠人工确保）。

### 1. 必须做 i18n，且以英文为默认

- 应用包**必须**包含 `i18n/` 目录，且**必须**提供 `i18n/en-US`——这是打包工具强制的，缺失会构建失败。
- `i18n/en-US` 是**默认语言和回退语言**：系统语言不受支持时回落到它。因此 `en-US` 必须是**完整可用的英文文案**，不能留空占位。
- `manifest` 的 `display_name`、`desc`、`changelog`，`app/ui/config` 的 `title`、`desc`，以及所有实际存在的 wizard 文件，用户可见字段都要改成 `${section.key}` 占位符，**不要写字面值**。
- 需要其他语言时，`zh-CN`、`ja-JP` 与 `en-US` 保持完全相同的 section 和 key，一个都不能少。

### 2. 应用内界面默认英文，且不得出现飞牛 / fnOS 品牌字眼

- **应用自己的界面文案默认用英文**（页面、按钮、提示、错误信息、日志中对用户可见的部分）。这是打包工具**无法校验**的，需要开发时自觉遵守。
- **不得出现 `飞牛`、`fnOS`、`fnnas` 等国内品牌字眼**，统一使用 `Fygo` / `Fygo OS`。覆盖范围包括：
  - `manifest` 的 `display_name`、`desc`、`changelog`、`maintainer`、`distributor`
  - `app/ui/config` 的 `title`、`desc`
  - `wizard/*` 的 `stepTitle`、`label`、`message`、`helpText`、选项 `label`
  - `i18n/*` 各语言文件内的全部文案
  - 应用页面模板、静态 HTML 的 `<title>`、页脚、许可证说明
  - 错误提示、日志中会展示给用户的字符串
- 模板里的 `ICON.PNG` / `ICON_256.PNG` 是通用占位图，**替换成自己应用的图标**时注意不要在图上残留国内品牌元素。
- **打包工具不会拦截品牌字眼**：实测把 `desc=飞牛 fnOS 应用` 写进 `manifest`，`fnpack` / `fygopack` 都能正常构建成功。这条只能靠人工检查，必要时在 CI 里加一条 grep 断言。
- 第三方开源项目的原始品牌名（如 `Emby Server`、`Jellyfin`）不属于禁用范围，保持原样即可；需要禁用的是**平台自身的国内品牌名**。

### 自检清单（境外版应用发布前）

- [ ] `i18n/en-US` 存在且为完整英文文案
- [ ] `manifest` / `app/ui/config` / `wizard/*` 的用户可见字段均已改为 `${...}` 占位符
- [ ] `i18n/en-US` 里声明的每个 key 都在引用处真实存在，引用处写的 key 也都在 `i18n/en-US` 里有值（工具不校验，需人工核对）
- [ ] 全包 grep 不到 `飞牛`、`fnOS`、`fnnas`（含大小写变体与 `FNNAS`）
- [ ] 应用界面默认语言为英文
- [ ] 其他语言文件与 `en-US` 的 section/key 完全一致
- [ ] 发布包已签名（`V1.3.3` 起默认强制），未使用 `--nosign`

## 打包工具约束

- **只装国内 `fnpack` 就够了**：`fnpack`（国内版）与 `fygopack`（境外版）是同源同版本工具（当前均为 `V1.3.3`），子命令和参数完全一致，**产出的 `.fpk` 格式相同且可互相构建对方模板的项目**。给境外版应用打包无需另装 `fygopack`，直接用 `fnpack`。
- **默认强制签名**：`V1.3.3` 起 `fnpack build` 要求开发者证书，未配置会失败。本地调试加 `--nosign`，或用 `fnpack cert import` 配置证书；需要分发或上架的包必须签名。详见 [fnpack.md](references/cli/fnpack.md#打包签名)。
- **证书由官方签发，自签证书无效**：用 `openssl` 自己生成的证书会被拒绝（`Invalid certificate.`）。首次 `cert import` 必须同时提供 `-key` 和 `-crt`，私钥必须是 RSA；证书有有效期，CI 长期运行要留意过期。完整报错对照见 [fnpack.md](references/cli/fnpack.md#证书要求与常见报错)。
- **两份模板有差异**：`fnpack create` 不生成 `i18n/`、`manifest` 写字面值；`fygopack create` 会生成 `i18n/en-US` 并写 `${common.*}` 占位符。跨版本发布时需按上一条自行转换，细节见 [fnpack.md](references/cli/fnpack.md#跨版本兼容)。

## Core References

| 分类     | 文档数 | 说明                               | 入口                                        |
| -------- | ------ | ---------------------------------- | ------------------------------------------- |
| 概览     | 1 篇   | 平台介绍与学习路径                 | [guide.md](references/guide.md)             |
| 快速开始 | 4 篇   | 环境准备、创建/测试/上架应用       | [quick-started/](references/quick-started/) |
| 开发指南 | 14 篇  | 架构、Manifest、权限、入口、网关、国际化等 | [core-concepts/](references/core-concepts/) |
| 应用案例 | 2 篇   | Native/Docker 应用实战案例         | [examples/](references/examples/)           |
| CLI 工具 | 2 篇   | fnpack、appcenter-cli              | [cli/](references/cli/)                     |
| 开放 API | 11 篇  | JS SDK、文件授权、页面能力和后端 API | [api/](references/api/)                     |
| 更新日志 | 5 篇   | 文档站点和开放 API 更新记录         | [update-log.md](references/update-log.md)   |

## 文档索引

### 📖 概览

| 文档     | 说明               | 链接                            |
| -------- | ------------------ | ------------------------------- |
| 欢迎加入 | 平台介绍、学习路径 | [guide.md](references/guide.md) |

### 🚀 快速开始

| 文档     | 说明                       | 链接                                                                      |
| -------- | -------------------------- | ------------------------------------------------------------------------- |
| 准备工作 | 环境要求、系统要求、技术栈 | [prerequisites.md](references/quick-started/prerequisites.md)             |
| 创建应用 | 应用创建流程               | [create-application.md](references/quick-started/create-application.md)   |
| 测试应用 | 应用测试与调试             | [test-application.md](references/quick-started/test-application.md)       |
| 上架应用 | 应用发布上架流程           | [publish-application.md](references/quick-started/publish-application.md) |

### 📘 开发指南

| 文档       | 说明                         | 链接                                                                          |
| ---------- | ---------------------------- | ----------------------------------------------------------------------------- |
| 应用框架   | fnOS 应用架构                | [framework.md](references/core-concepts/framework.md)                         |
| Manifest   | 应用配置清单                 | [manifest.md](references/core-concepts/manifest.md)                           |
| 环境变量   | 应用环境变量配置             | [environment-variables.md](references/core-concepts/environment-variables.md) |
| 应用权限   | 权限声明与管理               | [privilege.md](references/core-concepts/privilege.md)                         |
| 应用资源   | 资源配置与使用               | [resource.md](references/core-concepts/resource.md)                           |
| 应用入口   | 应用入口配置                 | [app-entry.md](references/core-concepts/app-entry.md)                         |
| index.cgi  | CGI 轻量入口                 | [index-cgi.md](references/core-concepts/index-cgi.md)                         |
| 统一网关   | 网关注册与鉴权               | [gateway-registration.md](references/core-concepts/gateway-registration.md)   |
| 用户向导   | 安装/升级/卸载向导           | [wizard.md](references/core-concepts/wizard.md)                               |
| 应用依赖   | 依赖管理                     | [dependency.md](references/core-concepts/dependency.md)                       |
| 中间件服务 | Redis、MinIO、RabbitMQ 等    | [middleware.md](references/core-concepts/middleware.md)                       |
| 运行时环境 | Python、Node.js、Java 运行时 | [runtime.md](references/core-concepts/runtime.md)                             |
| 图标       | 应用图标规范                 | [icon.md](references/core-concepts/icon.md)                                   |
| 国际化     | 多语言文本、占位符与校验规则 | [i18n.md](references/core-concepts/i18n.md)                                   |

### 💡 应用案例

| 文档            | 说明                 | 链接                                       |
| --------------- | -------------------- | ------------------------------------------ |
| Native 应用案例 | 从零创建 Native 应用 | [native.md](references/examples/native.md) |
| Docker 应用案例 | 从零创建 Docker 应用 | [docker.md](references/examples/docker.md) |

### 🔧 CLI 开发工具

| 文档          | 说明               | 链接                                              |
| ------------- | ------------------ | ------------------------------------------------- |
| fnpack        | 应用打包工具       | [fnpack.md](references/cli/fnpack.md)             |
| appcenter-cli | 应用中心命令行工具 | [appcentercli.md](references/cli/appcentercli.md) |

### 🔌 开放 API

| 文档             | 说明                                  | 链接                                             |
| ---------------- | ------------------------------------- | ------------------------------------------------ |
| 概述             | 开放能力范围和阅读顺序                | [overview.md](references/api/overview.md)        |
| 调用方式         | API Scope、JS SDK、后端 API 通用规则  | [calling.md](references/api/calling.md)          |
| 授权与文件       | 文件授权能力总览                      | [authorization/overview.md](references/api/authorization/overview.md) |
| 应用共享授权路径 | 管理员授权固定目录                    | [shared-access.md](references/api/authorization/shared-access.md) |
| 用户个人授权路径 | 当前用户授权目录或文件                | [user-access.md](references/api/authorization/user-access.md) |
| 文件权限检查     | 检查用户对文件或目录的 ACL             | [file-acl.md](references/api/authorization/file-acl.md) |
| 路径转换         | 转换内部路径为语义化展示路径           | [path-convert.md](references/api/authorization/path-convert.md) |
| 页面路由         | 打开文件、文件管理器和应用设置         | [routing.md](references/api/page/routing.md)     |
| 页面交互         | 页面标题、主题、语言和离开提示         | [ui.md](references/api/page/ui.md)               |
| 错误码           | JS SDK 和后端 API 错误码               | [error-codes.md](references/api/error-codes.md)  |
| 平台配置         | 读取语言、主题、系统版本和格式配置     | [platform-config.md](references/api/platform-config.md) |

### 📝 更新日志

| 文档       | 说明                          | 链接                                             |
| ---------- | ----------------------------- | ------------------------------------------------ |
| 2026-07-31 | 新增开放 API 和 API 文档索引   | [update-log.md](references/update-log.md)       |
| 2026-07-05 | 新增 llms.txt、fnpack V1.2.3  | [20260705.md](references/update-log/20260705.md) |
| 2026-05-09 | 统一网关文档补充              | [20260509.md](references/update-log/20260509.md) |
| 2025-12-31 | 文档组织调整、platform 字段等 | [20251231.md](references/update-log/20251231.md) |
| 2025-12-16 | 文档结构优化、入门示例调整    | [20251216.md](references/update-log/20251216.md) |

## 意图识别规则

### 入门相关
- "飞牛怎么开发" / "如何开发飞牛应用" / "fnOS 开发" → [prerequisites.md](references/quick-started/prerequisites.md)
- "环境要求" / "系统要求" / "准备工作" / "开发环境" → [prerequisites.md](references/quick-started/prerequisites.md)
- "系统架构" / "内核版本" / "支持的架构" → [prerequisites.md](references/quick-started/prerequisites.md)
- "技术栈" / "支持什么语言" / "用什么开发" → [prerequisites.md](references/quick-started/prerequisites.md)
- "平台介绍" / "学习路径" / "为什么开发" → [guide.md](references/guide.md)

### 应用创建相关
- "创建应用" / "新建应用" / "怎么创建应用" → [create-application.md](references/quick-started/create-application.md)
- "应用开发流程" / "开发步骤" → [create-application.md](references/quick-started/create-application.md)

### 测试相关
- "测试应用" / "调试应用" / "怎么测试" → [test-application.md](references/quick-started/test-application.md)
- "本地测试" / "实机测试" → [test-application.md](references/quick-started/test-application.md)

### 上架相关
- "上架应用" / "发布应用" / "提交审核" / "应用商店" → [publish-application.md](references/quick-started/publish-application.md)
- "怎么发布" / "如何上架" → [publish-application.md](references/quick-started/publish-application.md)

### 架构与配置相关
- "应用架构" / "fnOS 架构" / "框架" → [framework.md](references/core-concepts/framework.md)
- "Manifest" / "应用配置" / "manifest.json" / "配置文件" → [manifest.md](references/core-concepts/manifest.md)
- "环境变量" / "env" / "配置变量" / "ENV" → [environment-variables.md](references/core-concepts/environment-variables.md)
- "权限" / "应用权限" / "权限声明" / "privilege" → [privilege.md](references/core-concepts/privilege.md)
- "资源" / "应用资源" / "资源配置" / "resource" → [resource.md](references/core-concepts/resource.md)
- "入口" / "应用入口" / "入口配置" / "entry" → [app-entry.md](references/core-concepts/app-entry.md)
- "CGI" / "index.cgi" / "轻量入口" → [index-cgi.md](references/core-concepts/index-cgi.md)
- "向导" / "用户向导" / "引导页" / "wizard" → [wizard.md](references/core-concepts/wizard.md)

### 进阶功能相关
- "网关" / "网关注册" / "统一网关" / "gateway" → [gateway-registration.md](references/core-concepts/gateway-registration.md)
- "登录" / "认证" / "单点登录" / "SSO" / "authentication" → [gateway-registration.md](references/core-concepts/gateway-registration.md)
- "依赖" / "应用依赖" / "依赖关系" / "dependency" → [dependency.md](references/core-concepts/dependency.md)
- "中间件" / "中间件服务" / "middleware" → [middleware.md](references/core-concepts/middleware.md)
- "运行时" / "运行环境" / "runtime" → [runtime.md](references/core-concepts/runtime.md)
- "图标" / "Icon" / "应用图标" / "logo" → [icon.md](references/core-concepts/icon.md)
- "国际化" / "多语言" / "i18n" / "en-US" / "海外版" / "境外版" / "多语言应用" → [i18n.md](references/core-concepts/i18n.md)（先说明国内版没有国际化，仅在需要海外发布时引入）

### 应用案例相关
- "Native" / "原生应用" / "本地构建" / "原生构建" → [native.md](references/examples/native.md)
- "Docker" / "容器应用" / "Docker 构建" / "容器化" → [docker.md](references/examples/docker.md)
- "案例" / "实战" / "示例" → [native.md](references/examples/native.md) 或 [docker.md](references/examples/docker.md)

### CLI 工具相关
- "fnpack" / "打包" / "应用打包" / "打包工具" → [fnpack.md](references/cli/fnpack.md)
- "fygopack" / "境外版打包" / "海外打包" / "签名" / "--nosign" / "cert" → [fnpack.md](references/cli/fnpack.md)（说明 fygopack 与 fnpack 同源，直接用 fnpack 即可）
- "appcenter-cli" / "appcenter" / "命令行工具" / "CLI" → [appcentercli.md](references/cli/appcentercli.md)
- "install-local" / "本地安装" / "快速安装" → [appcentercli.md](references/cli/appcentercli.md)

### 开放 API 相关
- "开放 API" / "Open API" / "API 概述" / "应用中心 API" → [overview.md](references/api/overview.md)
- "调用方式" / "api-scope" / "JS SDK" / "后端 API" → [calling.md](references/api/calling.md)
- "文件授权" / "授权与文件" / "授权目录" → [authorization/overview.md](references/api/authorization/overview.md)
- "共享授权" / "管理员授权" / "固定目录" → [shared-access.md](references/api/authorization/shared-access.md)
- "个人授权" / "用户授权" / "pickUserFile" → [user-access.md](references/api/authorization/user-access.md)
- "文件权限" / "ACL" / "checkUserACL" → [file-acl.md](references/api/authorization/file-acl.md)
- "路径转换" / "convertPath" → [path-convert.md](references/api/authorization/path-convert.md)
- "打开文件" / "文件管理器" / "页面路由" → [routing.md](references/api/page/routing.md)
- "页面交互" / "主题" / "语言变化" → [ui.md](references/api/page/ui.md)
- "平台配置" / "系统版本" / "getPlatformConfig" → [platform-config.md](references/api/platform-config.md)
- "错误码" / "API 报错" → [error-codes.md](references/api/error-codes.md)

### 更新日志相关
- "文档更新" / "更新记录" / "changelog" / "最近更新" → [update-log/](references/update-log/)

## 国内版与境外版差异

飞牛有两套面向不同区域的开发者文档，**功能能力相同，但有取舍**：

| 维度 | 国内版 `developer.fnnas.com` | 境外版 `developer.fygonas.com` |
| --- | --- | --- |
| 产品名 | 飞牛 fnOS | Fygo OS |
| 语言 | 仅中文（`/en/` 为 SPA 兜底页，仍是中文） | 英语 + `/cn/` + `/ja/` |
| 打包工具 | `fnpack` | `fygopack`（同源同版本，可互换） |
| 国际化 | **没有** | **有**（`i18n/` 章节） |
| 更新日志 | **有**（完整历史） | 只有一句初始公告 |
| 打包签名说明 | 更新日志提及，文档页未写 | 完全未提 |
| `TRIM_API_TOKEN` | **有**环境变量说明 | 环境变量页缺失 |
| 后端平台配置 API | `trim.system.getPlatformConfig` | 英文/日文为 `trim.system.platformConfig`，`/cn/` 与国内版一致 |
| 上架方式 | 加群联系主理人 | 邮件 `app-review@fygo.io` |

**已知文档缺陷**：境外版英文与日文页面把后端平台配置 API 写作 `trim.system.platformConfig`，但前端 JS SDK 方法仍是 `getPlatformConfig`，且境外版自己的 `/cn/` 语言包与国内版都写 `trim.system.getPlatformConfig`。给用户写代码时**优先按国内版口径 `trim.system.getPlatformConfig`**，并提示这一分歧可能需要以实际系统版本验证。

## 技术栈

fnOS 基于 Linux (Debian) 内核，支持：
- **服务端**：Node.js、Python、Java、Go 等
- **前端**：HTML/JavaScript/CSS 及现代框架
- **架构**：x86_64 (AMD64) 及 ARM
- **系统版本要求**：fnOS 0.9.27 及以上

## CLI 工具速查

| 工具            | 用途                       | 安装                                                                                                                                                                                                                    |
| --------------- | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `fnpack`        | 应用打包（国内版；也可打包境外版应用） | 下载对应平台二进制文件：[fnpack-1.3.3-darwin-amd64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-darwin-amd64) / [fnpack-1.3.3-darwin-arm64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-darwin-arm64) / [fnpack-1.3.3-linux-amd64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-linux-amd64)，放到 PATH 中 |
| `fygopack`      | 应用打包（境外版，与 `fnpack` 等价） | [fygopack-1.3.3-darwin-arm64](https://static2.fygonas.com/fygopack/fygopack-1.3.3-darwin-arm64) 等，一般无需单独安装 |
| `appcenter-cli` | 应用管理（安装/卸载/日志） | fnOS 设备预装                                                                                                                                                                                                           |

## References

| 文件                                                   | 说明                               |
| ------------------------------------------------------ | ---------------------------------- |
| [references/guide.md](references/guide.md)             | 平台概览                           |
| [references/quick-started/](references/quick-started/) | 快速开始文档（4 篇）               |
| [references/core-concepts/](references/core-concepts/) | 开发指南文档（13 篇）              |
| [references/examples/](references/examples/)           | 应用案例文档（2 篇）               |
| [references/cli/](references/cli/)                     | CLI 工具文档（2 篇）               |
| [references/api/](references/api/)                     | 开放 API 文档（11 篇）             |
| [references/update-log.md](references/update-log.md)   | 文档和开放 API 更新日志             |
| [scripts/fetch-docs.py](scripts/fetch-docs.py)         | 文档同步脚本（基于 llms.txt 和 llms-full.txt） |
