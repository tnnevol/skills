# 文档索引

本技能不把生成型 API 目录和全部教程机械复制进 SKILL.md，而是把稳定规则提炼到参考文件，并保留官方文档索引。本索引按源项目 `0.4.0-rc.1` 整理。需要当前实现、完整类型声明或精确配置字段时，读取本地 deepseek-harness/docs 的中文文件；没有本地检出时使用下列线上文档页面。

## 按任务查找

| 任务 | 首选文档 | 说明 |
| --- | --- | --- |
| 运行命令、profile、patch、插件安装 | [在线快速开始](https://deepseek-harness.github.io/deepseek-harness/guide/quickstart) | 线上页面覆盖基础启动；CLI 的完整行为见本技能的命令行参考 |
| 使用 CLI 简写、配置 schema 和启动诊断 | [官方 CLI 参考](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/reference/README.zh.md) | `dsh <name>`、`--dump-config-schema`、HMR、插件兼容性和 `startup-*.log` |
| 安装源码、贡献者检查和日常命令 | [开发入口](https://deepseek-harness.github.io/deepseek-harness/develop/basic/) | 线上开发教程入口；源码门禁见本技能的命令行参考 |
| 了解整体结构 | [架构](https://deepseek-harness.github.io/deepseek-harness/reference/) | Cordis、profile、核心包、事件和能力归属 |
| 了解轮次、步骤和错误恢复 | [智能体生命周期](https://deepseek-harness.github.io/deepseek-harness/reference/agent-lifecycle) | 持久事件与实时事件的边界 |
| 了解工具执行顺序 | [工具执行流水线](https://deepseek-harness.github.io/deepseek-harness/reference/tool-execution-pipeline) | 分类、屏障、策略、执行、规范化和结果 |
| 了解 API Gateway | [API Gateway](https://deepseek-harness.github.io/deepseek-harness/reference/api-gateway) | Remote 声明、对象查找、Gateway、Connection 与生成流程 |
| 新增 Remote API | [GitHub 源文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/adding-a-remote-api.zh.md) | 五步实现、RemoteError、RemoteResult、测试和 `build:lib`；当前在线文档目录尚未单独发布此页 |
| 了解服务、提供方和使用方 | [能力服务](https://deepseek-harness.github.io/deepseek-harness/reference/capability-seams) | 能力 seam 和依赖图 |
| 从第三方插件索引安装组合包 | 本技能 [用户指南](user-guide.md)；[线上插件索引](https://deepseek-harness.github.io/deepseek-harness/guide/plugin-market) | 实验性「自定义插件索引」bundle（0.2.2 前叫插件市场）、JSON 索引源、确认安装与索引发布 |
| 把 Web UI 发布到反向代理后 | 本技能 [用户指南](user-guide.md)；[线上对外部署](https://deepseek-harness.github.io/deepseek-harness/guide/public-deployments) | `--public-url`、`--trusted-host`、`--tls-cert`/`--tls-key`、挂载前缀剥离与 cookie 作用域 |
| 卸载桌面端并清理本地数据 | [卸载 DSH 桌面端](https://deepseek-harness.github.io/deepseek-harness/guide/desktop-uninstall-cleanup) | 先移除 Desktop 注册的 `dsh` 命令，再删应用；可选清理脚本覆盖 `~/.dsh`、日志、缓存和 updater 目录，设置过 `DSH_HOME` 时需单独检查 |
| 理解 Web 搜索的默认行为 | 本地源项目 `docs/subsystems/web.zh.md`、`docs/upgrade-guide/v0.2.2-rc.4/web-search-deepseek-model-default/guide.zh.md` | 基础组合不设 `searchProvider`，按模型路由自动选择：`deepseek-official`/`deepseek-account` 路由用 `deepseek-official`（Messages 搜索，按 token 计费），其他路由用 `deepseek-search-api`；设置页新增「自动选择」。Exa/Perplexity 已移除 |
| 配置出站网络代理 | [网络代理指南](https://deepseek-harness.github.io/deepseek-harness/guide/network-proxy) | `HTTP_PROXY`、`HTTPS_PROXY`、`NO_PROXY`、企业 CA、直连范围和验证方法 |
| 配置模型与自定义提供方 | [模型配置](https://deepseek-harness.github.io/deepseek-harness/guide/providers) | 内置和自定义提供方、四种协议、模型目录探测、推理等级、图片能力；配置写在 profile 的 `cordis.patch.yml`（部署方可通过 home patch 提供 provider） |
| 向另一个 Session 发送消息 | 本地源项目 `docs/user/session-control.zh.md`、本技能 [用户指南](user-guide.md) | `session_send_message`（Web 组合默认 `disabled: true`，用 `tool-session-control` 行开启）、跨 Workspace/cwd、归档拒绝、subagent 目标不可用 |
| 自动电脑操作与 MCP | 本地源项目 `docs/user/guide/computer-use.zh.md`、`docs/user/guide/computer-use-mcp.zh.md` | 0.3.0-rc.2 起移入内置插件配置（`ui-cua.enabled` 按 profile 保存，0.3.0-rc.5 起默认开启，关闭设 `enabled: false`）；`cua-mcp` profile 作为 MCP 服务器对外提供；0.4.0 起「允许请求使用系统鼠标和键盘」默认开启（`blockSystemInput` 省略即允许请求、每会话首次需授权；设 `true` 禁止），窗口坐标 `relative` 改名 `normalized`，原生提供方默认注册 `computer-use` skill（`offerSkill` 默认 `true`）；源码运行需先构建辅助程序 |
| 导入 DeepSeek 官网对话 | 本地源项目 `docs/user/guide/deepseek-chat-import.zh.md` | 设置 → 通用 → 数据管理 → 导入 DeepSeek 会话；账号导入或 ZIP 上传；可切换聊天模式 |
| 了解核心准则 | 本地源项目 `docs/core-guidelines/README.zh.md` 及 `general`/`backend`/`frontend`/`data-exchange`/`prompt` | DSH 编码规范（沿用 C++ Core Guidelines 风格），每条规则有稳定编号；只读索引，不摘录进技能 |
| 使用 Python SDK | [Python SDK](https://deepseek-harness.github.io/deepseek-harness/guide/python-sdk) | SDK 安装、`sdk`/`sdk-minimal`、工作区、home、会话和显式启用编辑器 |
| 通过 GitHub Webhook 创建评审会话 | [GitHub 评审会话](https://deepseek-harness.github.io/deepseek-harness/guide/github-review) | 可选 overlay、签名校验、只读评审 Session 和专用端点 |
| 安排会话内提醒 | [会话内提醒](https://deepseek-harness.github.io/deepseek-harness/guide/schedule)、本技能 [用户指南](user-guide.md) | `schedule_create/list/view/edit` 四工具（0.2.2 改名）、RFC 5545 重复规则与三种投递目标；随 Web 组合内置（旧可选 bundle 已移除），`minimal`/`chat` preset 不声明 |
| 接入记忆 MCP | [记忆 MCP](https://deepseek-harness.github.io/deepseek-harness/guide/mcp-memory) | 默认关闭的 stdio/Streamable HTTP 示例、安装前置条件和安全边界 |
| 从零写 Cordis 插件 | [Cordis 框架教程](https://deepseek-harness.github.io/deepseek-harness/develop/cordis-tutorial/) | 七章可运行教程：插件、生命周期、服务、事件、配置、HMR、接入 harness |
| 写第一个 Harness 插件 | [第一个 Harness 插件](https://deepseek-harness.github.io/deepseek-harness/develop/basic/) | 在 Web UI 中加载本地插件 |
| 写工具 | [开发一个 Tool](https://deepseek-harness.github.io/deepseek-harness/develop/basic/tool) 与 [工具编写参考](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-a-tool) | 先看最小示例，再看执行和展示约定 |
| 写配置、服务或事件 | [插件配置](https://deepseek-harness.github.io/deepseek-harness/develop/basic/config)、[服务与依赖](https://deepseek-harness.github.io/deepseek-harness/develop/framework/service)、[事件系统](https://deepseek-harness.github.io/deepseek-harness/develop/framework/events) | schema、依赖注入、事件分发和自动清理 |
| 选择扩展层级 | [能力的三层拆分](https://deepseek-harness.github.io/deepseek-harness/develop/practice/) | 基础包、运行时 overlay 和面向模型能力的边界 |
| 编写 LLM 适配器实战 | [LLM 适配器](https://deepseek-harness.github.io/deepseek-harness/develop/practice/llm-adapter) | 从 `ctx.llm` 注册到流式协议和测试 |
| 编写运行时 Cordis 工具 | [运行时 Cordis 工具](https://deepseek-harness.github.io/deepseek-harness/develop/practice/dynamic-cordis) | 在会话中动态挂载受信任工具及其生命周期 |
| 写模型适配器 | [添加 LLM 适配器](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-an-llm-adapter) | 流式协议、工具调用、取消和错误 |
| 发现模型目录 | 本地源项目 `packages/llm/llm-pi-ai/README.zh.md` | `openai-completions`、`openai-responses`、`anthropic-messages`、`google-generative-ai` 的模型列表发现与响应规范化；0.4.0 起 pi-ai 目录移除部分模型并调整容量，请求图片缺省宽高上限 2000 像素（`requestImageMaxDimension` 可覆盖） |
| 管理 Session 格式 | 本地源项目 `docs/session-format-status.zh.md`、`docs/persistence-changes/2026-09-16-session-format-v4.zh.md`、`packages/session/session-format-v3-to-v4/README.zh.md` | V4 当前写入器、V4 定稿状态、V3→V4 迁移、工具结果角色和不可变 generation；当前线上未单独发布此页 |
| 接入 Web 对话节点 | [Conversation 组装](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/conversation) | 可回放事件族、客户端适配和三条摄入路径 |
| 编写 PTC 程序 | [PTC 运行时](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/ptc-runtime) | `ctx.ptcRuntime`、绑定命名空间、受管 Node 执行和结构化错误 |
| 请求用户回答 | [用户交互](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/user-questions) | `ctx.userQuestions`、作用域 answerer、计时问题与迟到回复、计划审阅意图和运行时根权限 |
| 使用宿主级 Schedule | [定时提醒](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/schedule) | 重复规则（RFC 5545）、三种投递目标、暂停/恢复/立即执行和发送记录保留；随 Web 组合内置 |
| 使用 MCP 资源 | 本地源项目 `docs/subsystems/mcp.zh.md`、`packages/mcp/mcp-resources/README.zh.md` | MCP 工具与资源的连接、作用域和配置；默认服务器仍不自动启用 |
| 预览 Office 文档 | 本地源项目 `docs/subsystems/office-kit.zh.md`、`packages/document/office-kit/README.zh.md` | 有界 Office 渲染/转换/重算（`officeKit` 服务）、原生/WASM 引擎与 Web 预览 |
| 使用语音输入 | 本地源项目 `docs/subsystems/voice-input.zh.md`、`packages/experimental/voice-input-bundle/README.zh.md` | 实验性语音识别、准备状态、临时音频和草稿插入 |
| 使用 DeepSeek 账号模型 | 本地源项目 `packages/account/deepseek-account/README.zh.md`、`packages/llm/llm-deepseek-account/README.zh.md` | 账号授权、账号模型路由和凭据生命周期；默认 profile 是否挂载需以当前组合为准 |
| 使用会话持久化 | [会话持久化](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/persistence) | `ctx.sessionPersistence`、`SessionHandle`、JSONL 提供方、刷盘和单写者约束 |
| 使用会话投影 | [会话投影](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/session-projection) | `ctx.sessionProjections`、状态折叠、客户端快照和变更流 |
| 创建 OTel 上报通道 | 本地源项目 `packages/telemetry/otel/README.zh.md`、`docs/subsystems/otel.zh.md` | `ctx.otel` 共享服务、独立事件/Session 通道、4 MB 请求上限和调用方关闭责任；当前线上未发布 OTel 子系统页 |
| 隔离 Windows 子进程写入 | 本地源项目 `packages/sandbox/sandbox-windows-acl/README.zh.md` | 受限令牌、能力 SID ACE、Low 完整性标签和 `AclSandbox` 直接 API |
| 聊天模式工具与工作目录上下文（0.3.0-rc.5） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.2/chat-tools/guide.zh.md` | 内置 `chat` 预设只允许可用的 `web_search`/`web_fetch`，其他工具调用返回 `UNKNOWN_TOOL`；省略常规工作目录提示，`optional-working-directory-context` 的 `required: false` 与 persona 的 `includeRuntimeContext: false` 配合 |
| 电脑操作默认提供 `computer-use` skill（0.3.0-rc.5） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.2/computer-use-skill/guide.zh.md` | 原生提供方 `offerSkill` 默认为 `true`；内置 skill 改写用 `offerSkill: false` 关闭；内置 skill 优先于用户目录/自定义目录同名 skill，项目内同名 skill 仍优先 |
| 自动电脑操作默认开启（0.3.0-rc.5） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.2/cua-default-enabled/guide.zh.md` | `ui-cua.enabled` 默认 `true`；要关闭在 patch 设 `- id: ui-cua` / `config: { enabled: false }` 或用插件页开关；应用授权与系统输入限制不变 |
| 会话内容搜索（0.4.0） | 本地源项目 `docs/subsystems/session-search.zh.md` | 独立全文搜索约定 `ctx.sessionSearch`（`search()`/`stream()`）、六个语义字段（`title`/`prompt`/`response`/`thinking`/`tool-call`/`tool-result`）与 UTF-16 高亮；base 与 Web 挂载 `session-search-sqlite`；工具 `session_search`/`session_event_search` 改用可选 `fields`；Remote `session/search` 由 `session/searchStream` 取代 |
| 工作区拥有环境（0.4.0） | 本地源项目 `docs/subsystems/workspace.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.1/workspace-environment/guide.zh.md` | `workspace` 存储域 v3：工作区有 `defaultEnvironmentId` 与有序目录资源；`Workspace.path`/`status()` 移除，改 `ctx.workspaceRegistry.environments.mainDirectory(id)`/`setResources`；多个工作区可共享目录；Schedule/Webhook 用 `workspaceId`（`schedule` 存储域 v3） |
| 辅助模型（0.4.0） | 本地源项目 `docs/user/guide/providers.zh.md`、`packages/llm/auxiliary-model/README.zh.md` | `auxiliary-model` 共用行（`model` 默认 `automatic`：账号 Flash → API key Flash → 主模型）与 `auxiliary-model-<任务>` 偏好行（标题/时间线/翻译/自动审查）；`model` 可设 `auxiliary`/`primary`/固定 provider+model；翻译提供方改名为 `llm`；辅助请求可能上传会话日志 |
| Wire 与 Agent API 0.4.0 变化 | 本地源项目 `docs/subsystems/core.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.2/agent-loop-create/guide.zh.md`、`docs/upgrade-guide/v0.3.0-rc.4/agent-factory-start/guide.zh.md` | `ctx.agentLoop.create()` 移除，改用 `ctx.agents.create()`/`createFromData()`/`resume({ resumeSessionId })`；`AgentFactory.start` 取代三个工厂方法；`agent/request-error` → `agent/request-finish`；`ctx.agentLoop` 不再直接建 Agent；`agentCarrier` → `scopeTarget(agent, agent)` |
| Cordis 关联服务键与事件选项（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.4.0-alpha.1/cordis-associate-colon/guide.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.1/cordis-event-options/guide.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.2/cordis-std-timer/guide.zh.md` | 关联服务键改 `:`（`remote:<namespace>`、`connection:authentication`、`uiSession:sessionStatus`）；`ctx.on()/once()` 第三参数改 `EventOptions` 对象（`{ prepend: true }`）；timer 服务键改 `std:timer`（`ctx.std.timer`） |
| 执行宿主策略与工作区（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.3/exec-host-policy-rename/guide.zh.md`、`exec-host-allowed-hosts`、`exec-host-workspaces`、`v0.3.0-rc.4/ssh-connect-timeout` | `tool-exec-host` 改名 `exec-host-policy`，`ctx.toolExecHosts` → `ctx.execHostPolicy`；每个 Session 有允许主机列表，`allowHostSwitch` 移除；仅列表多于一台时提供 `list_host`/`change_host`；SSH 连接默认 10 秒超时（`connectTimeoutMs` 可调）；主机上的文件夹作为工作区添加 |
| 子代理输出与 fork（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.4/subagent-results/guide.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.1/subagent-parent-options/guide.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.2/subagent-fork-step/guide.zh.md` | 移除 `outputSchema`/`structured`/`structured_output`，子代理直接返回最终输出（检查 `stopReason`）；`parentAgentOptionsForDelegation` 移除；进程内 fork 继承已记录事件（执行中步骤除外），继承到 `turn/start` 后预设锁定，独立预设用 `spawn` |
| 压缩配置变化（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.4/compaction-basic-retain-keys/guide.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.1/compaction-pressure-trigger/guide.zh.md` | `compactionRetries` 成为未知键会让插件加载失败；默认引用近期对话（`quoteRatio` 0.16、`quoteTokens` 32768），`retainTail: true` 保留原始尾部；阈值默认 `thresholdRatio` 0.9、`headroomTokens` 32768，不再扣除输出上限 |
| 启动凭据必需（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.4/credentials-required-at-startup/guide.zh.md` | `credentials` 条目激活失败会让 `web`/`acp`/`sdk`/`sdk-preset` 启动失败并退出 1；修复 `.credentials.yaml` 或权限，或在 patch 用 `disabled: true` |
| 工具注册表选择器移除（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.4/tool-registry-selector/guide.zh.md` | `@deepseek-ai/dsh-agent-tool-presentation` 不再随附；自定义 preset/profile 直接声明 `tool-registry-native` 或 `tool-registry-ptc` 根注册表 |
| 会话端点与持久化（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.3/session-history-events/guide.zh.md`、`v0.3.0-rc.4/session-persistence-deletion-members`、`v0.3.0-rc.2/session-persistence-fork-continuation` | `session/page` → `session/events`，`session/search` → `session/searchStream`；`SessionPersistence` 新增 `capabilities()`/`reserveDeletion()`；`parentSource` 为 `{ sessionId, endSeq, continuation }`；`session.fork` 不再接受 `origin`，侧边对话用 `sidechat.fork`，且只在已存储事件处截断 |
| 移除 workflow 与 ralph（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.3.0-rc.3/workflow-ralph-removal/guide.zh.md` | 移除 `workflow`、`ralph` 工具、执行引擎与 `@deepseek-ai/dsh-experimental-ralph-bundle`；子系统页 `docs/subsystems/workflow.zh.md` 已删除；委派任务改用 subagent |
| Forge 子服务与工作树拆分（0.4.0） | 本地源项目 `docs/subsystems/forge.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.2/forge-service-domains/guide.zh.md`、`v0.3.0-rc.4/forge-worktree-split` | `ctx.forge` 分 `status`/`actions`/`code`/`review`/`discussion`/`viewer` 六个子服务（`inject` 列出所需的）；`findByHead` 失败返回 `ForgeFailure`；工作树选项移到 `ctx.worktrees`/`ctx.worktreeUi` 与 `@deepseek-ai/dsh-client-ui-worktree` |
| 工作区文件与 Profile 界面（0.4.0） | 本地源项目 `docs/upgrade-guide/v0.4.0-alpha.2/explicit-hostid-workspace-files/guide.zh.md`、`docs/upgrade-guide/v0.4.0-alpha.2/workspace-session-stop-session-ids`、`docs/upgrade-guide/v0.4.0-alpha.1/workspace-client-environments` | `workspaceFiles` RPC 改收 `(sessionId, { path, hostId? }, ...)` 并要求绝对路径，`WorkspaceFileScope.roots` 取代 `workspaceRoot`；`workspace/session-stop` 改收 `{ sessionIds }`；`workspace/follow` 与 `WorkspaceView` 携带环境，界面改为编辑工作区对话框（`workspace.edit`） |
| 迁移到 Schedule 可选 bundle | 本地源项目 `docs/upgrade-guide/v0.1.7-rc.2/` | `patch: entry schedule not found` 的原因和插件管理页迁移步骤 |
| 新会话复用空白 Session | 本地源项目 `docs/upgrade-guide/v0.2.1-rc.2/new-session-blank-reuse/guide.zh.md` | rc.2 起新会话复用工作区首个未开始、未归档的空白 Session；被复用会话保留创建时的 preset 装配 |
| 从 0.2.2 升级到 0.3.0-rc.2 | 本地源项目 `docs/upgrade-guide/v0.2.2-rc.5/` 到 `v0.3.0-rc.2/` | 140 份迁移指南：Node 24.22.3、工具根注册表、React 19 客户端、session-data / session-store 拆分、document 工具改名、CUA 内置、session-control 默认关闭等；需要时按目录查阅 |
| 从 0.3.0-rc.5 升级到 0.4.0-rc.1 | 本地源项目 `docs/upgrade-guide/` 下 `v0.3.0-rc.2/` 到 `v0.4.0-alpha.3/` 各目录 | 本次新增 53 份迁移指南：workflow/ralph 移除、exec-host-policy 改名与允许主机、workspace 环境与 `workspaceId`、session-search、Forge 子服务、子代理输出、压缩、辅助模型、Cordis 冒号键与事件选项、凭据启动必需、Node PTC scoped-repl、CUA 系统输入默认允许等；按目录查阅 |
| 添加 Web 设置卡片 | [新增设置卡片](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-a-settings-card) | 宿主端配置命名空间、客户端卡片、凭据和版本号 |
| 支持图片和文件附件 | 本地源项目 `docs/subsystems/attachment.zh.md`、`packages/attachment/attachment/README.zh.md` | 图片校验与规范化、通用文件原样保存、文件上传凭证、读取和可回放引用 |
| 声明文件交付和轮次改动 | 本地源项目 `docs/subsystems/deliverables.zh.md`、`packages/deliverables/tool-present/README.zh.md`、`packages/deliverables/workspace-changes/README.zh.md` | `present`、`deliverables/presented`、`workspace/changes`、文件卡片和当前 Host 生命周期 |
| 预览工作区文件 | [工作区](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/workspace) | `workspaceFiles` 的文本分页、字节窗口、目录列举、变更流和 Session 授权；详细 API 见本地 `packages/api/workspace-files/README.zh.md` |
| 使用用户反馈 | 本地源项目 `docs/subsystems/feedback.zh.md`、`packages/feedback/command-feedback/README.zh.md` 和 `packages/feedback/message-feedback/README.zh.md` | `/feedback`、Session 反馈、逐消息反馈、固定分类和版本冲突；当前线上文档清单未单独发布此页 |
| 提供 Web 客户端 API | [Web Client 架构](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/web-client)、[客户端 Slots](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/slots) | 宿主端 Remote、Connection、Gateway、客户端状态和类型化槽位 |
| 使用客户端资源和右侧 Sidebar | [客户端资源](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/client-resources)、[右侧 Sidebar](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/sidebar-right) | `dsh-resource://`、资源订阅、tab 导航、文件预览和面板组合 |
| 使用 `@file` 文件引用 | [会话引用](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/session-reference)，本地源项目 `packages/context/file-reference/README.zh.md`、`packages/context/file-reference-local/README.zh.md` | 仅含路径的补全、命名空间匹配和 `read` 工具衔接；当前线上文档清单未发布包页 |
| 使用子代理和后台任务 | [子代理](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/subagent)、[后台任务](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/jobs) | 一次性子代理、可继续激活、能力检查和任务生命周期 |
| 使用智能体团队 | 本地源项目 `docs/subsystems/agent-team.zh.md`、`packages/team/agent-team/README.zh.md` 和 `packages/team/tool-agent-team/README.zh.md` | 子代理树共享任务 DAG、按 Session 开关、四个任务板工具与比较并交换；成员协作走 subagent 控制工具 |
| 导出 Web 会话 | 本地源项目 `packages/session-query/session-log-export/README.zh.md` | `/export`、认证下载路由、会话树和附件 ZIP；当前线上文档清单未发布此页面 |
| 查看内置智能体模式 | 本地源项目 `packages/bundle/web-app/presets/` 和 `packages/bundle/base/README.zh.md` | 五个随附 preset（`standard` 标准 / `chat` 聊天 / `ptc` PTC / `minimal` 极简 / `cordis` 创造）的工具集合与提示词；base 默认文件工具为 `read`、`write`、`edit` |
| 发布和安装插件 | [打包与安装插件](https://deepseek-harness.github.io/deepseek-harness/develop/basic/publish) | dsh.bundle、dsh.profile 和安装顺序 |
| 使用 Web UI 配置模型 | [使用 Web UI](https://deepseek-harness.github.io/deepseek-harness/guide/quickstart)、[配置模型](https://deepseek-harness.github.io/deepseek-harness/guide/providers) | 模型、提供方、凭据和工作区 |
| 使用 SDK 或 ACP | [Python SDK](https://deepseek-harness.github.io/deepseek-harness/guide/python-sdk)、本技能的[命令行与 profile](cli.md) | SDK、极简 SDK、标准输入输出协议和 ACP profile |
| 排查并发、清理和安全问题 | [本技能的架构与运行时](architecture.md) | 线上站点暂未单独发布防御性模式页面 |
| 选择测试层级 | [本技能的主文档](../SKILL.md#排错与验证) | 线上站点暂未单独发布测试策略页面 |

## Cordis API

需要查询 Cordis 原生接口时按主题读取：

- [Context](https://deepseek-harness.github.io/deepseek-harness/reference/cordis-api/context)：上下文、插件、服务和 effect。
- [Events](https://deepseek-harness.github.io/deepseek-harness/reference/cordis-api/events)：事件声明和分发。
- [Fiber](https://deepseek-harness.github.io/deepseek-harness/reference/cordis-api/fiber)：插件实例生命周期。
- [Service](https://deepseek-harness.github.io/deepseek-harness/reference/cordis-api/service)：服务注册和依赖。
- [Plugin Registry](https://deepseek-harness.github.io/deepseek-harness/reference/cordis-api/registry)：注册表和作用域。

从零学习时按 docs/cordis-tutorial/01 到 07 顺序阅读，不要跳过第 2 章的清理、第 3 章的依赖和第 4 章的事件。

## 子系统与生成目录

docs/subsystems/ 每个页面负责一个子系统，包含数据结构、服务、事件和生成的 Cordis API。常用页面包括：

- boot、core、invariants：profile 启动、可选 bundle 清单、HMR、agent 接口、agent handle 和循环驱动。
- session、persistence、session-query、session-search：会话事件、持久化、检索与回放，以及独立的全文搜索约定（`ctx.sessionSearch`）。
- session-projection：按提交事件维护领域状态，并生成客户端可见快照。
- llm-streaming：消息、内容块、流式分片和适配器。
- tools、approval、user-questions、ptc-runtime：工具注册、执行策略、人类问答和 PTC 代码运行。
- deliverables：`present` 文件交付、`deliverables/presented` 事件和 `workspace/changes` 轮次改动摘要。
- filesystem、shell、subprocess、terminal、sandbox：进程与文件能力。
- extensions、skills、subagent、jobs：动态扩展、技能、子 agent 和后台任务（`workflow` 子系统页已在 0.4.0 删除）。
- web-client、slots、client-resources、sidebar-right、conversation：宿主端与客户端架构、资源订阅、右侧面板、类型化槽位和对话组装。
- session-reference：`@file` 文件引用、会话引用和模型可见路径约定。
- attachment：持久图片和文件附件、规范化、上传和不透明引用；当前线上文档清单未发布此页面，请读取本地源项目文档。
- agent-team：子代理树共享任务板、按根 Session 开关与任务归属；成员创建/消息/中断走 subagent 控制工具。
- settings、credentials、storage、workspace：配置、凭据、非会话存储和工作区。
- schedule、mcp、office-kit、voice-input：宿主提醒（随 Web 内置）、MCP 资源、Office 渲染/转换/重算（工具名 `document_*`）和实验性语音输入。
- account、exec-host、im、read-aloud、shared-texture（0.2.3 新增子系统）：DeepSeek 账号与请求凭据、执行宿主注册表（SSH/本地 daemon，原名 environment）、IM 自动化、实验性朗读与共享纹理。
- forge、liveshare：实验性代码托管变更请求 seam（`ctx.forge` 及其 `status`/`actions`/`code`/`review`/`discussion`/`viewer` 六个子服务、`ctx.forgeSession`、`ctx.forgePanel`），以及把会话分享给外部 viewer 并对其轮次施加沙箱上限的 LiveShare bundle。
- otel：共享 OTel 上报通道、普通事件与 Session 日志通道的职责边界。
- web、web-server、client-modules：网络提供方、HTTP 路由和浏览器插件图。

完整列表见[子系统中文索引](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/)。这类页面可能由源码生成；遇到类型漂移时运行源项目的 pnpm run verify-type-equiv，不要在技能仓库中手工复制整个目录。

docs/config-catalog.zh.md、docs/tool-catalog.zh.md、docs/persistence-catalog.zh.md 和 docs/experimental-persistence-catalog.zh.md 属于配置、工具、持久化目录；docs/cli-help.zh.md 是生成的 CLI 帮助。0.3.0-rc.2 起 `docs/module-graph.zh.md`、`docs/graph-atlas.zh.md` 与 `docs/event-producer-consumer.zh.md` 已从 `docs/` 移除，不要引用。它们适合查具体键名或关系，不能替代架构文档。

## 文档维护约束

- 中文页面与英文页面成对维护；源项目的生成器和配对检查拥有最终规则。
- 普通文档写当前状态和操作方法，历史背景放在 postmortem 或 Agent Note，不要混入技能的使用规则。
- 一个事实只保留一个权威位置；本技能只复制稳定且高频的操作规则，其余通过索引指向源文档。
- 需要更新本技能时，先更新或拉取 deepseek-harness，再比较本文档中的 CLI 命令、profile 初始化、HMR、配置 schema、插件兼容性、默认工具、Remote 契约、会话格式、会话持久化、文件交付、轮次改动、可选集成和事件顺序。当前技能对应源项目 `0.4.0-rc.1`；版本间破坏性行为优先读 `docs/upgrade-guide/` 下的迁移指南。
