# 架构与运行时

本文整理 docs/architecture.zh.md、docs/cordis-primer.zh.md、docs/agent-lifecycle.zh.md、docs/tool-execution-pipeline.zh.md、docs/capability-seams.zh.md、docs/api-gateway.zh.md、docs/session-format-status.zh.md、docs/subsystems/persistence.zh.md、docs/subsystems/session-projection.zh.md、docs/subsystems/subagent.zh.md、docs/subsystems/ptc-runtime.zh.md、docs/subsystems/deliverables.zh.md、docs/subsystems/attachment.zh.md、docs/subsystems/feedback.zh.md、docs/subsystems/user-questions.zh.md、docs/subsystems/workspace.zh.md、docs/subsystems/schedule.zh.md、docs/subsystems/session-search.zh.md 和 docs/subsystems/forge.zh.md 的稳定规则。改动 packages/ 前先阅读源项目当前版本的架构文档（本页按 `0.4.0-rc.1` 整理）。

## Cordis 基础

Cordis 是 dsh 的插件运行时：

- 插件向共享 Context 贡献服务、事件和可逆副作用。
- 服务通过稳定的 ctx.<key> 暴露，消费方通过 inject 声明依赖，不直接绑定具体提供方。
- 事件通过 TypeScript 声明合并获得类型；分发模式包括 emit、parallel、serial 和 waterfall。`ctx.on()`/`ctx.once()` 的第三个参数是 `EventOptions` 对象（如 `{ prepend: true }`），不再接受布尔简写。
- 关联服务键名使用 `:`（`remote:<namespace>`、`connection:authentication`、`uiSession:sessionStatus`），JavaScript 属性访问仍是 `ctx.remote.<namespace>`；运行时仍兼容旧 `.` 键名但不输出告警，后续会移除。timer 服务键现在是 `std:timer`，`ctx.timer` 由 `ctx.std.timer` 取代。
- ctx.on()、注册表和 ctx.effect() 建立的注册属于插件生命周期；卸载和 HMR 时必须撤销。
- 没有需要修改的特权内核，新增能力应作为插件挂载到现有树中。

waterfall 是环绕式中间件。只做观察或标注的监听器必须调用 next()；不调用代表有意短路并接管决策。对 agent/request、agent/pre-step、llm/stream 和工具流水线尤其要遵守这一点。

## Profile、组合包与 patch

运行中的 dsh 是一棵插件树。profile 是 Harness home 中具名的组合，组合包是可以被上层 patch 覆盖的 Cordis 配置与代码分发单元。

核心组合通常包括：

| 组合包 | 作用 |
| --- | --- |
| @deepseek-ai/dsh-base | 模型、工具、持久化、沙箱、审批、设置、凭据和基础遥测 |
| @deepseek-ai/dsh-web-app | 浏览器应用与 Web 运行时 |
| @deepseek-ai/dsh-headless | 一次性任务运行器，不带服务器 |
| @deepseek-ai/dsh-sdk-app | 通过标准输入输出提供 SDK 运行时 |
| @deepseek-ai/dsh-sdk-minimal | 独立的极简 SDK 运行时，固定完整权限 |
| @deepseek-ai/dsh-acp-app | 通过标准输入输出提供 ACP 运行时 |

基于 `dsh-base` 的 profile 默认使用 `read`、`write` 和 `edit` 文件工具；`str_replace_editor` 需要通过 patch 显式启用。`dsh-sdk-minimal` 不继承 base，只提供按平台选择的持久 shell，并使用未压缩 JSONL 保存会话。

其他常见可选能力包括 `@deepseek-ai/dsh-ptc-runtime`（代码工作工具的执行 seam）、`@deepseek-ai/dsh-tool-present` 与 `@deepseek-ai/dsh-workspace-changes`（交付物与轮次改动摘要）、`@deepseek-ai/dsh-user-questions`（人类问答）、`@deepseek-ai/dsh-mcp-resources`（MCP 资源）、`@deepseek-ai/dsh-office-kit`（Office 渲染/转换/重算，面相模型的工具是 `@deepseek-ai/dsh-tool-document` 的 `document_*`，取代原 `dsh-tool-office`/`office_*`）和 `@deepseek-ai/dsh-deepseek-account`（账号状态与授权）。`@deepseek-ai/dsh-web-app` 已自带 Schedule（`schedule` 与 `ui-schedule` 两行）；`@deepseek-ai/dsh-experimental-schedule-bundle` 已移除。它们是否生效取决于当前 profile 的 bundle 列表和 patch；包安装存在不代表能力已经挂载。

配置层按以下顺序生效：组合包列表 → profile 的 cordis.patch.yml → $DSH_HOME/cordis.patch.yml → 命令行 --patch。各层按顺序应用，同一行后应用的层覆盖前层；patch 替换整行 config，不是递归合并。因此修改时要保留依赖注入、!!js 表达式和其他未改动字段。`dsh-hmr` 负责启用配置层的串行重载；未挂载它的 profile 修改后需要重启。`credentials` 条目在 `web`/`acp`/`sdk`/`sdk-preset` 等 profile 中是启动必需项：激活失败会 `startup failed` 并以退出码 1 退出；需要在无凭据存储时运行可在 patch 中 `disabled: true`（`headless` 已禁用，`sdk-minimal` 与 `cua-mcp` 不含该条目）。

## 服务、事件与能力 seam

一个可替换能力由三种角色组成：

1. 服务定义（Service Definition）：定义接口、类型和事件契约。
2. 服务提供方（Service Provider）：提供具体实现，例如本地文件系统、DeepSeek 模型或 JSONL 持久化。
3. 使用方（Consumer）：使用该能力，常见形式是工具、智能体驱动器或 UI 适配器。

先找已有 seam，再决定是否新增接口。常用服务和归属：

| 需求 | 主要机制 |
| --- | --- |
| 添加模型提供方 | 在 ctx.llm 注册适配器 |
| 添加面向模型的能力 | 在 ctx.tools 注册工具 |
| 改变会话的能力集合 | 组装 agent preset，并按需隔离 realm |
| 添加 shell 或终端 | 注册 ctx.shell、ctx.terminals 后端 |
| 添加用户命令 | 在 ctx.commands 注册 |
| 添加后台任务 | 在 ctx.jobs 注册，使用任务工具消费或停止 |
| 添加文件系统或策略 | 注册 ctx.fs 提供方，或监听 fs/* 事件 |
| 限制进程 | 使用 ctx.sandbox 后端或策略事件 |
| 添加审批或人工问题 | 使用 ctx.approval、ctx.userQuestions |
| 添加压缩、目标或计划 | 使用 ctx.compaction、ctx.goals、ctx.planMode |
| 添加 Web 检索 | 注册 ctx.web 提供方 |
| 搜索会话内容 | 使用 `ctx.sessionSearch`（`search()`/`stream()`，base 与 Web 组合已挂载 `session-search-sqlite`），见下文「会话搜索」 |
| 配置辅助模型请求 | 使用 `ctx.auxiliaryModel`（`auxiliary-model` 行与 `auxiliary-model-<任务>` 偏好行），见「模型配置与工具注册表补充」 |
| 添加 Web 会话节点 | 注册 ConversationNodeDefinition 和对应渲染器 |
| 添加 Web 设置卡片 | 宿主端注册设置区块，客户端在同一设置命名空间注册设置项 |
| 添加图片或文件附件 | 使用 ctx.attachments 负责校验、持久化和读取；通用文件按字节原样保存 |
| 声明用户要接收的文件 | 使用 `present` 工具记录 Session 文件路径，不复制文件内容 |
| 提供 Web 文件预览 | 使用 `ctx.workspaceFiles` 与 `ctx.resources`，按 Session 身份提供有界读取和变更流 |
| 添加 @file 补全 | 使用 ctx.fileReferences，并挂载与 read 工具一致的文件引用提供方 |
| 添加跨会话读取 | 使用 ctx.sessionQuery 或 ctx.sessionReferenceResolver |
| 持久化会话日志 | 使用 ctx.sessionPersistence 获取 SessionHandle，并由持久化提供方写入 |
| 添加会话格式版本 | 增加相邻迁移包、更新格式目录和发布状态，不直接改写旧 generation |
| 添加用户反馈 | 使用 `sessionFeedback` 或 `messageFeedback` 写入日志，不启动模型轮次 |
| 添加会话派生状态 | 使用 ctx.sessionProjections 注册投影单元，并由 stateOf() 或 snapshot() 读取 |
| 添加宿主端与客户端 API | 宿主端控制器使用 @Remote，客户端通过 ctx.remote 调用生成契约 |
| 添加 OTel 上报通道 | 使用 ctx.otel 创建独立的事件或 Session 日志通道，调用方拥有授权、脱敏和关闭 |
| 限制 Windows 子进程写入 | 挂载本地沙箱后由 @deepseek-ai/dsh-sandbox-windows-acl 作为 runner，或直接使用其 AclSandbox API |
| 创建/打开/fork 会话数据 | 使用 `ctx.sessionData`（`@deepseek-ai/dsh-session-data` + `@deepseek-ai/dsh-session-data-persisted`），见下文「会话数据」 |
| 在另一台机器上执行函数 | 使用 `ctx.execHosts` 注册表（`dsh-exec-host`，原名 `dsh-environment`）及其 SSH/本地 provider；Session 可用主机与当前主机由 `ctx.execHostPolicy` 管理（0.4.0 前为 `ctx.toolExecHosts`） |
| 管理工作区与文件夹 | 使用 `ctx.workspaceRegistry`；工作区拥有默认环境（目录资源），用 `environments.mainDirectory(id)` 读取主目录，见「工作区与环境」 |
| 读取或操作 PR/MR | 使用 `ctx.forge` 注册/查找；对单个变更请求的调用分到 `status`/`actions`/`code`/`review`/`discussion`/`viewer` 六个子服务，见「Forge 与变更请求」 |
| 接收 IM 消息并派发 | 使用 `im/message` 事件链与 `ctx.im`（实验性 IM 自动化），受 `im_*` 工具访问 |
| 朗读助手回复 | 使用实验性 TTS 服务（`read-aloud`、`text-to-speech`），按 Provider 路由 |
| 跨 Session 发消息 | 使用 `tool-session-control`（Web bundle 的 `tool-session-control` 行，默认 `disabled: true`） |

## 宿主端、客户端与 Remote

dsh 把运行时分为宿主端和客户端两个 aggregate。宿主端拥有模型、工具、会话、工作区、设置和文件等实际能力；客户端只持有浏览器状态、渲染模型和对宿主端的调用代理。不要因为两侧都有同名 Context 就把它们放进同一个 TypeScript program，否则会产生声明合并冲突。

跨边界能力按以下路径流动：

~~~text
宿主端 Service / Controller
  @Remote 或 @RemoteScope
    -> Typert 生成客户端投影
      -> 客户端 api-remotes 挂载 ctx.remote
        -> Connection 负责认证、连接代际、相关性和流式载荷
          -> Gateway 负责分发、取消、逻辑流和转发事件
            -> 客户端模型与 UI 适配器
~~~

宿主端的控制器只声明可安全暴露的方法，生成的 `/remote` 类型和运行时贡献由构建流程维护。客户端应通过 `ctx.remote` 或作用域中的 `agentCtx.remote` 调用，不要自行拼接 HTTP 请求或直接暴露宿主服务。设置、文件引用、会话导出和对话节点都遵循这条边界。

能力事件属于已有 seam 的策略扩展点，不要为了一个拦截器复制整个提供方。完整服务、包和事件关系见文档索引中的子系统与生成目录。

### Remote 结果与失败

Remote 端点是面向一元调用的类型化契约。客户端方法返回 `RemoteResult<T>`，不会因为宿主端业务失败而拒绝；调用方应在 `if (!result.ok)` 分支中检查 `error.code`，需要把失败交给上层时再 `throw result.error`。Remote 失败统一使用 `RemoteError`，通过 `RemoteErrorDetailsMap` 声明 `<domain>/<reason>` 错误码；Gateway 未归类的异常才折叠为 `gateway/internal`，取消一元调用使用 `gateway/cancelled`。不要创建异常类家族，也不要用 `instanceof` 判断传输协议失败。

客户端通过 `ctx.remote.<namespace>` 或作用域中的 `agentCtx.remote` 调用。固定宿主事实从 `ctx.remote.$host` 读取；它提供 `home` 和 `isLoopback` 普通值，不提供订阅或代际计数器。Remote 仍只覆盖一元方法，流式数据、分页、会话投影等使用各自的协议。新增端点时按[新增 Remote API 实操手册](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/adding-a-remote-api.zh.md)执行。

## 智能体轮次与工具流水线

一个步骤是一轮模型请求及其工具调用；一个轮次包含零个或多个步骤。典型顺序如下：

~~~text
turn/start
  领取下一步输入与一条排队消息
  agent/pre-step
  step/start
  agent/request -> prepareCall -> request/header 与 request/context
  system/message、user/message -> deriveMessages()
  llm/stream -> agent/assistant-stream -> assistant/message 或 assistant/attempt
  tool/call* -> tools/pre-execute -> tools/execute -> tools/post-execute -> tool/result*
  step/end
  agent/turn-stopping
turn/end
~~~

持久会话事件包括 `turn/*`、`step/*`、`system/message`、`user/message`、`assistant/message`、`assistant/attempt`、`tool/*`、`request/*`、`agent/inbox/*` 和 `compaction/*`；实时 `agent/*` 事件负责队列、状态、输入、请求、流式输出、拦截、继续执行和错误恢复。模型可见内容必须从持久日志派生；`agent/assistant-stream` 的实时分片不能替代结算后的 assistant 事件。0.4.0 起每次模型请求尝试结束都会派发 waterfall 事件 `agent/request-finish`（不论成功失败：`reason` 为 `FinishReason`，失败时取 `reason.failure`；`config` 是本次调用配置），旧的 `agent/request-error` 已移除；返回 `{ kind: 'retry' }` 会丢弃并重发该次尝试，监听器必须先检查结束原因。

工具调用会先分类并按屏障和有界滚动池调度，再按顺序执行前置策略、并发主体和后置处理。独占调用形成屏障，安全并行调用受 `maxParallelToolCalls` 限制。执行过程中应使用单调 guard 防止后续监听器撤销拒绝；规范结果、错误和展示内容必须分别处理。新增工具时不要让 UI 卡片格式污染模型结果。

支持工具动态更新的路由可以在运行期间增删工具。更新必须进入持久会话事件并按已准备调用的路由能力重建后续 schema；客户端可将更新显示为准备、开始或结果阶段，但这些 UI 状态不能替代工具事件或模型可回放事实。**0.2.3-alpha.3 起工具执行器改为根注册表**：`@deepseek-ai/dsh-tool-registry-native`/`-ptc` 取代 `tool-executor-*`，`ctx.tools.setRoot(registry)` 取代 `setExecutor()`；`ToolRegistry` 只有 `register`/`include`/`get`/`getAll`，没有 `execute`；每个模型步骤前 AgentLoop 用 `ctx.tools.getAll(agent)` 捕获 `ToolStep`；`register(tool, { when })`、`resolve()`、`executable()`、`definitions()`、`schemas()`、`createRunCodeTool()` 已移除，按 Agent 提供工具用 `AgentToolRegistry.set(agent, names)`；`ToolDefinition.guidance` 持有该工具可用时才显示的提示词段，`ToolExecution` 携带 `definition`。`@deepseek-ai/dsh-agent-tool-presentation` 选择器已移除（0.4.0），自定义 preset/profile 直接声明原生或 PTC 根注册表（`tool-registry-native` 支持 `allow` 允许列表）。

PTC 代码工作工具通过 `ctx.ptcRuntime` 执行模型编写的程序，运行时只负责绑定、程序、日志和结构化结果，不直接拥有工具或会话语义。提供方能力由 `language`、`isolation` 和沙箱描述声明；代码执行失败应作为结构化结果返回，调用方误用才拒绝。当前 Node 后端在受管进程中执行，Python 后端为实验性能力。0.4.0 起 `@deepseek-ai/dsh-ptc-runtime-node` 始终使用严格模式 `scoped-repl`（`executionMode`、`scriptPersistence`、`replScoped` 与 `./configuration` 已移除）：顶层 `return` 被拒绝；跨调用状态保留取决于 `PtcRunRequest.stateOwner` 是否传入——`run_code` 传 Agent，每个存活所有者常驻一个进程（默认 512 MiB V8 堆上限、无空闲过期回收），一次性沙箱提权与共享运行时嵌套调用省略它并使用临时进程。`CuaAccess.ptcConfiguration()` 只返回 `{ persistent }`。

## Agent 创建与工厂（0.4.0）

消费方通过 `ctx.agents` 获取由调用方持有的 `AgentHandle`：`ctx.agents.create({ sessionId?, agentOptions?, meta? })` 创建 Agent 与 Session（省略 `sessionId` 时由注册表生成共用 ID，可启动空白会话），`ctx.agents.createFromData(data, options?)` 接管新建、导入或 fork 得到的可写数据，`ctx.agents.resume({ resumeSessionId, agentOptions?, setup?, signal? })` 重新打开已存储的 Session。`ctx.agentLoop.create()` 已移除（`@deepseek-ai/dsh-agent-loop` 仅保留默认工厂注册）；`ctx.agents.register()` 已移除，测试改用 `@deepseek-ai/dsh-agent-loop-testkit` 的 `registerTestAgent(ctx, agent)`。`AgentFactory` 契约改为 `AgentFactory.start(ownerCtx, request: AgentStartRequest)`，按 `request.kind`（`create`/`data`/`resume`）分支；`setup(agentCtx, agent)` 在 `session/created` 之后、Agent 注册之前执行，失败会清理作用域与 Session。`agentCarrier(agent)` 由 `@deepseek-ai/dsh-scope` 的 `scopeTarget(agent, agent)` 取代（`agentEvents(ctx, agent)` 默认使用同一目标）。`JobRegistry` 新增抽象方法 `detach(id, caller?)` 与 `JobEvent` 的 `'detached'` 分支：前台 shell 调用以 `attached: true` 注册，转入后台名册前不出现在 `job.list`/`job_list`。

## 会话日志与可回放性

会话日志是模型所见上下文的唯一来源，`deriveMessages()` 从日志生成模型历史。V4 将系统提示词作为 `system/message` surface 节点记录，`assistant/message` 保存精确的紧凑 stream，未提交模型尝试保存为 `assistant/attempt`，并增加 `tool` 角色消息、`developer/message`、生产者来源和工具延迟加载标记。模型请求中的每项输入都必须能从日志重建；如果新增模型可见上下文，应：

1. 扩展 SessionEventMap。
2. 让日志渲染逻辑派生该内容。
3. 用恢复、fork、快照或真实组合测试证明回放一致。

实时 agent/* 事件可以协调工作，但不能代替需要持久化的 session 事件。agent.followup() 的回执不是完成结果，不要用单次 agent/status 或 whenIdle() 推断某条消息已经完成。

## 会话格式与迁移

当前写入格式由 `SESSION_FORMAT_VERSION` 标识为 V4；定稿状态为 `latestFinalizedVersion: 4`，发布记录为 `latestReleasedVersion: 4`（证据标签 `dsh-v0.2.0-rc.2`）。包版本、投影缓存版本和测试 fixture 文件名都不是格式权威。V4 的规范信封要求 `request/header` 不携带 `system`，空的 `tools` 与 `adapterDefaults` 省略，surface 事件使用受约束的 `surfaceOp` 与来源引用。

已发布格式通过 v0→v1→v2→v3→v4 的相邻迁移链恢复；V3→V4 由 `@deepseek-ai/dsh-session-format-v3-to-v4` 提供。JSONL 的 v0 产物是 `session.jsonl[.zstd]`，v1 及后续产物使用 `session.vN.jsonl[.zstd]`；`stat`、`list` 和 `open` 选择最高规范 generation，读取旧 generation 时只在内存中转换，写入时在源文件旁排他发布最终版本命名的后继。已发布文件不重命名、不替换、不删除，未来版本以格式不支持错误拒绝。

V3 到 V4 会把 canonical 工具结果提升为 `tool` 角色消息、引入 `developer/message` 和生产者来源、根据直属子会话证据补齐父级 `subagent/catalog`，并重映射受审计的序号引用；它不修改设置或文件。新增格式时应创建相邻迁移包、更新格式目录与发布状态，并覆盖迁移、准入、拒绝和原生重新打开测试。

## 会话持久化句柄

`ctx.sessionPersistence` 是会话日志的后端接缝，提供 `create()`、`open()`、`stat()` 和 `list()`，并提供服务级 `flush()`；`create()` 与 `open(id, 'write')` 返回 `SessionHandle`。句柄统一提供 `read()`、`append()`、`flush()` 和 `close()`，避免消费方绕过后端直接按会话编号读写。**0.2.3-alpha.4 起应用层改用 `ctx.sessionData`**：`@deepseek-ai/dsh-session-data` 提供抽象服务（`SessionDataService`），`@deepseek-ai/dsh-session-data-persisted` 是它的 provider；`ctx.sessionData.create(id, meta?, options?)`、`ctx.sessionData.open(id, { mode: 'write' })`、`parentData.fork(childId, { at, meta? })` 创建/打开/派生数据，再经 `ctx.agents.createFromData(data, { mode })` 或 `ctx.sessions.prepare(data, options)` 发布 Session。`@deepseek-ai/dsh-session` 已不再是插件，只保留库；`@deepseek-ai/dsh-session-store` 是提供 `ctx.sessions` 的插件。旧静态工厂 `Session.create`/`SessionStore.create` 已移除。`ArraySessionData` 的构造函数需要第二个参数——创建它的 `sessionData` 服务。

只有通过句柄获取的会话才会持久化。`append()` 是尽力写入，`flush()` 是耐久屏障并会物化空会话；写句柄采用进程内单写者所有权，读句柄不能变更，关闭是幂等的并会等待待写操作完成。随附的 `dsh-session-persistence-jsonl` 还使用跨进程租约排除其他进程写入同一会话，默认每个会话使用一个 `.jsonl.zstd` 追加文件，`compression: 'none'` 时使用换行文本。

恢复时不要把中断轮次直接截断原始日志；agent-loop 通过写句柄补写合成的关闭事件，查询侧只在内存中平衡冷日志。新增持久化消费方时应覆盖句柄读写、单写者、刷盘、关闭、格式拒绝和崩溃尾部语义。

0.3.0-rc.2 起 fork 的 `SessionPersistence.create(header, { parentSource })` 中 `parentSource` 为 `{ sessionId, endSeq, continuation }`：`continuation` 是子会话自有事件（从 `endSeq` 起连续），各后端从父会话已存储日志读取继承前缀（`ctx.agents.create` 的 `parentSource` 仍是 `{ sessionId, endSeq }`）。`session.fork` 不再接受 `origin`，侧边对话改由 `sidechat.fork` 创建；`session.fork` 只在已存储事件处截断（不含冷读取内存中补出的 `interrupted` `turn/end`），没有可截断的已结束轮次时返回 `session/fork-unavailable`。0.3.0-rc.4 起 `SessionPersistence` 增加抽象成员 `capabilities()`（返回 `{ delete: boolean }`）与 `reserveDeletion(id, options?)`（返回带 `delete()`、`release()` 的 `SessionDeletionReservation`）；随附 JSONL 支持删除，SQLite 报告 `delete: false`。Remote 的 `session/page` 已移除，读取会话历史统一用 `session/events`。

## 会话投影

`dsh-session-projection` 提供 `ctx.sessionProjections`。注册表只订阅一次 `session/event`，把每个已提交事件增量折叠到领域投影单元；领域贡献方只实现纯 `init` 与 `apply`，客户端收到的是已经计算好的完整视图，不需要自行折叠事件。**0.3.0-alpha.1 起每个投影单元的状态注册在 `ctx.sessionData` 的 State Map 上**（`ctx.sessionData.register({ key, init, apply, stateVersion?, stateSchema? })`，返回同时可 await 出 `SessionStateHandle` 的 disposer）；`SessionProjectionRegistry` 注入 `sessionData`，自身只保留 view、推送与 snapshot。`evaluateState`、投影的 `checkpoint`/`restore`/`restoreFloor`/`viewCheckpoint`/`hydrate` 与 `cachedSnapshot` 已移除。

宿主侧用 `data.getState(key)` / `data.getStates(keys?)` 读取状态，客户端视图用 `getProjections(session, keys?)` 同步读取（`snapshot()` 与 `snapshotData()` 已弃用并转调它）；存在多个 unit 时 `meta`/`error` 随快照返回。消费方应在依赖中声明 `sessionProjections`，缺少注册表或必需投影键时明确失败；不能用静默默认值掩盖能力缺失。投影结果按 `Object.is` 判断是否真正变化，必要时通过 `viewKey` 或变更流驱动客户端更新。

会话的新类型约定还区分 `SessionSeq` 与 `SessionLogOffset`：前者表示事件在会话日志中的序号，后者表示日志范围、前缀长度或读取偏移。两种品牌虽然序列化后都是数字，但不能在 API、投影水位线或持久化边界中混用。

## 图片附件与富内容

图片附件属于持久化的跨层能力，不要把临时浏览器地址、路径或提供方 URL 直接塞进会话事件或模型消息。通过 `ctx.attachments` 完成以下操作：

- 使用 `validateImage` 校验 PNG、JPEG、WebP 或 GIF；批量上传使用 `saveImages` 时，先完成整个批次的校验，再开始任何写入。
- 使用 `saveImage` 或 `saveImages` 持久化规范化图片，使用 `readImage` 读取；默认存储在 `<DSH_HOME>/attachments/v1`。本地实现限制为每条消息最多 20 张、源图总量不超过 200 MiB、单张不超过 20 MiB、64,000,000 像素和单边 8192 像素，规范化默认长边 2048 像素且编码数据不超过 4 MiB。
- 只有协议边界的 `EncodedImageAttachment` 可以承载规范 Base64，入口使用 `admitEncodedImages`；会话事件和模型输入只携带不透明的 `ImageAttachmentRef` 及元数据。
- `readImageRequest` 按路由的像素和字节策略生成并缓存模型请求版本；`imageHostPath` 只询问提供方持有的宿主位置，不代表当前工具执行环境一定可读，使用前必须由当前执行文件系统判断。

需要扩展图片能力时，先确认附件已经持久化，再设计事件、恢复、规范化和前端渲染路径；不能只在浏览器状态中保存图片。

通用文件附件沿用 `ctx.attachments` 的持久化边界，但按字节原样保存，不设图片格式或大小限制；会话事件只保存不透明的文件引用、文件名、字节数和摘要，模型通过文件工具按需读取。浏览器的 `ctx.fileUpload` 负责按 Session 上传、进度、取消和暂存凭证，凭证在 prompt 接纳时消费。

## 文件交付与工作区文件

`@deepseek-ai/dsh-tool-present` 是面向模型的显式交付工具：文件必须已经存在且能由当前 Session 文件系统访问，调用只把路径和可选说明写入 `deliverables/presented`，不会复制文件内容；一次调用最多声明 4 个文件。用户要接收通过 shell 或代码运行时生成的文件时，创建或修改完成后应调用它，并在最终回复前完成调用；仅提及路径不构成交付。

Web 的 `workspaceFiles` 服务按 Session 身份提供 `read`、`readBytes`、`readAll`、`readRelated`、`stat`、`list` 和 `changes`。文本读取是有界行窗口，字节读取是有界原始窗口；文件读取由组合文件系统决定是否可访问，`list` 与 `changes` 只允许 Session 工作区。客户端资源通过 `dsh-resource://file/session/<sessionId>/...` 地址订阅文件元数据和变更，不应自行拼接宿主路径或绕过 Remote。0.4.0 起六个 `workspaceFiles` RPC（`read`、`readBytes`、`stat`、`changes`、`list`、`search`）改为接收 `(sessionId, location: { path, hostId? }, ...)` 并要求绝对 `path`（相对 `readBytes` 传绝对 `options.baseFile` 时除外）；`WorkspaceFileScope.roots` 取代 `workspaceRoot`（值为 `{ host, rootDir }` 列表），`FileAddress` 可带 `hostId`（`?host=<hostId>`）；`officeKit.render` 与 `officePreview.open` 要求绝对路径和含本机根的 scope。

`@deepseek-ai/dsh-workspace-changes` 在顶层轮次开始/结束时通过 git 快照和文件工具整文件捕获记录 `workspace/changes`。事件只保存轮号；`ctx.workspaceChanges.summary(sessionId, seq)` 和 `diff(sessionId, seq, index, signal)` 在当前 Host/Session 存活期间提供文件列表、行数和逐文件 diff。它不记录子 Agent Session，也不把摘要送入模型请求。

## 用户反馈

`/feedback`、`ctx.sessionFeedback` 和 `ctx.messageFeedback` 将用户反馈作为仅写日志事件保存，不进入 `deriveMessages()`，也不会启动或中断模型轮次。Session 级反馈使用固定 `FeedbackCategory` 分类；逐消息 `put`、`delete` 通过 `ifVersion` 做乐观并发校验，过期版本返回冲突，删除不是隐私擦除。

## 遥测与 OTel 通道

base 组合挂载 `@deepseek-ai/dsh-otel`，提供 `ctx.otel` 共享服务：普通埋点用 `ctx.otel.createEventReporter(options)`，完整 Session 事件用 `ctx.otel.createSessionLogReporter(options)`；每个通道拥有独立的 exporter、resource、instrumentation scope 和队列，选项显式提供 endpoint、scope、resource attributes、队列设置和诊断回调，服务本身没有部署默认值，也不继承环境中的授权 header。Session 通道把每条完整事件保留为一个记录，未压缩请求不超过 4,000,000 字节（`maxRequestBytes`），请求串行发送。调用方负责授权、脱敏、字段选择和把关闭注册到自己的 fiber；仅挂载服务不会创建传输或采集数据。

产品遥测适配器 `ctx.productTelemetry` 发送显式提交的分析事件；桌面交互采集 `ctx.productAnalytics` 只在 Desktop profile 启用，普通 Web 客户端不采集产品事件。Session 上传适配器默认 `FEEDBACK_ONLY`，由 `ctx.sessionTelemetry` seam 捕获、脱敏并交给后端。

## 用户问题与提醒

`ctx.userQuestions.ask()` 通过作用域化 answerer waterfall 等待人类回答。带 `agent` 的请求只允许运行时根 Agent，委托子 Agent 没有 Web answerer，不能把持久谱系当作人类交互权限；`plan-review` 意图只改变呈现，不改变答案结构。计时问题通过 `askTimed()` 在有界前台窗口内等待：超时返回 `{ pending: true, callId }`，问题仍可回答；Client 通过 `attachWait` 流接手剩余时长，无人接手时超时只中止前台 waterfall 专属的 signal，不取消轮次。**0.3.0-rc.5 起阻塞请求也可带 `timeoutMs`**（1–2147483647 的整数）：Host 在事件中给出 `timeout.id`，只有请求所有者可通过 `watchTimeout` 观察剩余时间或 `holdTimeout` 永久取消本次超时；观察或断开连接不会暂停计时。到期后 Host 中止本次请求并以 `ASK_TIMED_OUT` 拒绝 `ask()`，Turn 不受影响。`wait` 与 `timeoutMs` 互斥。`userQuestions` Session 投影把计时 `ask_user_question` 调用折叠为 open/continued 与 settled 两个集合；只有请求头声明了带 `timeout` 参数的 timed schema 才被跟踪，阻塞式 legacy 调用不进入投影。迟到的回答在消息获准成为 `user/message` 时把已继续的问题移入 settled。

Schedule 是宿主级存储和投递能力，与 Session 加载状态分离；任务绑定原始 Session，支持 `after`、`at`、`every`、`daily`、`weekly`、`cron`、`rrule` 七种时间规则，投递为普通 follow-up，不中途 steer 当前轮次。随发行版 `@deepseek-ai/dsh-web-app` 已内置 `schedule` 与 `ui-schedule`；`standard`、`cordis`、`ptc` preset 声明时钟读数和四个 `schedule_*` 工具，`minimal` 与 `chat` 不声明。旧可选 bundle `@deepseek-ai/dsh-experimental-schedule-bundle` 已移除。0.4.0 起新会话目标的 `create` 用 `workspaceId` 指定工作区（从该工作区环境的主目录开始），`create.cwd` 只表示不属于任何工作区的会话，两者至多其一；`schedule` 存储域升到版本 3，指向已删除工作区的任务每次投递以 `workspace/not-found` 失败、不创建会话，直到重选工作区。Webhook 的 `WebhookSessionRequest` 用 `workspaceId` 或 `workspacePath` 二选一，`workspace.rename` 接受与其他工作区相同的标题。

**工作目录运行时上下文（0.3.0-rc.5）**：`dsh-working-directory-context` 新增 `required` 配置（默认 `true`，目录行在关闭可选运行时上下文时仍保留）；预设要省略该行时在自身作用域挂载本插件并设 `required: false`，同时把 persona 的 `includeRuntimeContext` 设为 `false`（`chat` 预设即是如此）；目录验证仍由 Host 执行一次。

PTC 运行时、MCP 资源、Office 渲染/转换/重算、SSH、语音输入、朗读、浏览器/计算机操作（0.3.0-rc.2 起移入内置插件配置，0.3.0-rc.5 起默认开启）、IM 自动化和 DeepSeek 账号模型路由都是可选 seam。它们通过独立 package 或 profile patch 加入运行时；扩展或排错时先确认当前 profile 是否真的挂载对应 service、client 和 provider。

## 文件引用与 `@file`

文件引用 seam 只负责路径发现和 mention 格式，不拥有文件系统访问，也不会把文件内容附在提示词中。`ctx.fileReferences.list(agent, query, signal)` 返回指定工作区内仅含路径的候选；选中后格式化为 `@path` 或 `@"path with spaces"`。浏览器通过 `fileReferences/list` Remote 使用同一能力。

本地工作区使用 `@deepseek-ai/dsh-file-reference-local`，并确保它与实际生效的 `read` 工具使用同一命名空间。模型要查看被引用文件，仍必须显式调用 `read` 工具；`.gitignore` 不会自动改变补全范围，需使用提供方的排除目录配置。

## 子代理

`ctx.subagents` 是按名称注册的可选提供方集合，支持一次性和可继续两种形态。一次性运行返回最终结果；可继续子代理拥有持久 Session、至多一个进程内 Activation，并通过 `sendMessage()`、`interrupt()` 和列表控制后续工作。提供方在启动前通过 `SubagentCapabilities` 声明是否支持路由覆盖（`agentOptions`）、深度限制、工具过滤和 persona；缺少能力时应明确返回 `UNSUPPORTED_CAPABILITY`，不能静默忽略请求。0.4.0 起 `SubagentStartRequest.outputSchema`、`SubagentCapabilities.outputSchema`、`SubagentResult.structured` 与 `STRUCTURED_OUTPUT_TOOL` 已移除：子代理直接返回助手最终输出，读 `result.output` 前先检查 `stopReason`；`parentAgentOptionsForDelegation` 也不再导出，改用 `parent.model.current()` 与 `resolveChildAgentOptions(parent, requested, childDepth)`。进程内 fork 现在可继承父级已记录事件（执行中的步骤除外，可能包含排队输入），继承到 `turn/start` 后预设已锁定（`ctx.agentPresets.select()` 返回 `agent-preset/locked`）；需要独立预设时用 `provider: 'spawn'`。

可继续子代理的模型消息只允许相邻 parent/child 关系：running 目标在最近步骤边界接收，waiting 目标被唤醒，无 Activation 的目标冷恢复后接收。`subagentCatalog` 投影按父会话事件顺序列出直接子级的持久身份、模式和标签，不加载或恢复子代理；一次性子代理不进入可继续列表。中断只取消当前轮次并保留未领取的 inbox，消息接受后的调用方取消不撤销已发布运行。**`list_agents` 结果自 0.2.2-rc.5 起为 `{ running, limit, agents }`**（`running` 统计调用方所在树的已占用子代理槽位，不含根代理）；base 与 Web 的 `standard`/`cordis`/`ptc` preset 仍为 `tool-subagent-control` 设 `config.interrupt: false`，即默认不提供 `interrupt_agent`。

## 智能体团队（Agent Teams）

Agent Teams 随基于 base 的 profile 提供（不再需要显式安装实验性包），核心是一块由整棵子代理树共享的**任务 DAG**。`ctx.agentTeams` 承载任务板；成员发现、创建、消息和中断已归入标准 subagent 控制能力，不再由 Team 提供。

任务每次变更都会递增 `revision`，更新必须使用比较并交换；`writeScopes` 是规范化的提示性路径前缀，不是文件锁。`blockedBy` 边必须指向未删除任务并维持无环。状态为 `pending`（未开始或已释放）、`in_progress`（携带负责人）、`completed`（满足依赖）和 `deleted`（保留墓碑）。

**按 Session 选择**：`agentTeam.enabled` 记录根 Session 的选择，新 Session 默认关闭；`team/mode` 事件记录显式选择。只有根可调用 `setEnabled`，后代共享该模式。Web 在模型与推理等级菜单提供**使用智能体团队**开关，`/team on`、`/team off` 命令已移除。0.4.0 起该菜单开关还会把选择保存为新根 Session 的默认值 `agent-team.defaultEnabled`（重启后保留）；`TeamService.Config(raw).defaultEnabled` 是实时引用（`resolved.defaultEnabled.get()`）。工具可用性在步骤准备时确定；关闭 Team 保留任务和子代理，已获准的操作继续完成，排队操作在开始时检查当前模式。

包名（rc.2 起由 experimental 转正）：`@deepseek-ai/dsh-agent-team`、`@deepseek-ai/dsh-tool-agent-team`、`@deepseek-ai/dsh-client-ui-agent-team`。原 `@deepseek-ai/dsh-experimental-agent-team-profile` 组合选项已退役，由 base 与 Web 组合直接提供。**已退役语义**：旧 roster（`TeamMemberSnapshot`）与同伴邮箱（`TeamMessageId`、`team-message` source）仅作历史解码保留，不再投递；`TeamId` 是品牌化根 `SessionId`，`TeamTaskId` 使用 `task-<n>`。

## 执行宿主（exec-host，0.3.0-rc.1 起，原名 environment）

`dsh-exec-host` 提供 `ctx.execHosts` 注册表：`ExecHostInfo` 含不透明的 `ExecHostHandle` 与 `displayName`，`list()`/`get(handle)` 读取注册项，`exec-hosts/change` 事件在注册/注销后触发。提供方有 `@deepseek-ai/dsh-exec-host-local`（本地）与 `@deepseek-ai/dsh-exec-host-ssh`/`-ssh-config`（SSH，每个新连接启动 `daemon.js serve --stdio` 进程；`exec-host-ssh` 的 `connectTimeoutMs` 默认 10000，连接超时可调大，优先于 SSH 配置文件中的 `ConnectTimeout`）。通过 `define(fn, options)` 绑定自包含函数与发起端处理函数得到 `ExecHostRunner`，每次运行占用目标进程一个 worker 线程；参数、结果与发起端值通过结构化克隆复制（可携带 `Uint8Array`、`undefined`、Date、Map、Set）。0.2.3-alpha.4 起协议为 1.0，旧整数协议 3 的守护进程会被拒绝。

**主机策略改名（0.3.0-rc.3）**：原 `@deepseek-ai/dsh-tool-exec-host` 包和 `tool-exec-host` 插件 id 改名为 `@deepseek-ai/dsh-exec-host-policy` / `exec-host-policy`；`ctx.toolExecHosts`（`ToolExecHostService`）→ `ctx.execHostPolicy`（`ExecHostPolicyService`），投影 `toolExecHost` → `execHostPolicy`，错误类 `ExecHostSelectionError`（`EXEC_HOST_SELECTION_INVALID`）。每个 Session 有一份允许主机列表，在插件修改前只含本机：`allowedHosts(session)` / `setAllowedHosts(session, hosts)` 读写列表（`AllowedHost` 描述一台机器），`currentHost(session)` 返回 `{ kind: 'local' }` 或 `{ kind: 'exec-host', id, cwd }`，`setCurrentHost(agent, host)` 选择当前主机（返回 promise，要求机器在列表中）；`hosts()`/`selectionOf()`/`set()` 及旧类型 `ToolExecHost`/`ToolExecHostSelection` 已移除，`allowHostSwitch` 设置也已移除（用 `canSwitchHosts(session)`）。只有当列表多于一台机器时模型才获得 `list_host` 与 `change_host`（工具名与参数不变），列表之外的主机按策略风格拒绝（`HOST_NOT_ALLOWED`）；列表不包含本机时 `ctx.workingDirectory.set()` 改到其他目录需指明列表中的主机，进入 worktree 会以 `WORKTREE_HOST_UNSUPPORTED` 失败。执行主机 bundle（`client-ui-exec-host`）改用「添加其他机器上的文件夹」创建工作区（其行需 `workspaces` 设置），新会话不再能在输入框选择或清除主机；`execHostOption` Remote 移除 `state`/`setSelection`/`clearSelection`，新增 `watchHosts`/`connect`/`createWorkspace`。

## IM 自动化（0.2.3-alpha.3 起）

IM 保存每条被接纳规则接受的消息，并通过 `im/message` 事件链派发给已挂载的插件；`im-session-commands` 在其他监听器之前响应斜杠命令。没有任何插件接手且提及了机器人的消息，在其机器人接纳规则的 `access.dispatch` 配置了分派会话时交给该分派会话处理，否则忽略；`dispatch` 需指定 agent 预设、模型路由与绝对工作目录。宿主负责会话记录、消息存储（每个聊天递增序号支持按序号读取历史）、带持久化回执的发送与轮次活动状态。模型工具：`im_send`、`im_reply`、`im_read`、`im_read_file`、`im_read_image`、`im_send_file`、`im_history`、`im_members`（`@deepseek-ai/dsh-im`）。属实验性、可选 bundle（`im-bundle`）。0.4.0 起 `ctx.im` 增加 `sendMarkdown`、`resolveChat`、`threadChat`、`members` 与 `markdown`；托管会话用 `setChat` 取代 `bind`，`ImChat` 支持话题线程的 `parent`/`rootMessage`。

## DeepSeek 账号（0.2.3-alpha.1 起）

`dsh-deepseek-account` 通过系统浏览器完成登录，把授权作为凭据 seam 的一条记录保存，并向 Host 消费方释放按请求的账号凭据：`resolveRequestCredential(url)` 仅限 Host，未登录、凭据删除中或目标地址不在 `inferenceOrigin` 内时返回 `undefined`；否则返回带 `headers`（`x-dsh-auth-token`）的 `AccountRequestCredential`。消费方不直接调用它，而是经 `ctx.deepseekAuth` 供 `deepseek-account` 模型路由与 DeepSeek Web 提供方索取；账号路由和 Web 让携带该 token 的模型、Files、Search、Fetch 请求受 `revoked` 信号约束，退登即结束。账号资料/余额/会话投影由 `account` Remote 命名空间提供，不把 token 或 PKCE 私密数据交给浏览器。

## 朗读与共享纹理（0.2.3-alpha.3 起，实验性）

- **朗读（read-aloud）**：把已完成的助手回复读出来，三个角色是服务定义（`text-to-speech`，按具名 Provider 路由文本）、DeepSeek Provider（`text-to-speech-deepseek`，调用云端接口）与 Remote 消费者（`read-aloud`，为浏览器规划并合成回复），由可选 bundle `read-aloud-bundle` 与消息按钮组合。
- **共享纹理（shared-texture）**：`@deepseek-ai/dsh-shared-texture` 定义抽象 Host 服务 `SharedTexture`、把渲染端导出为 `ctx.sharedTexture` 的 Client 插件与渲染端类型（`SharedTextureClientExport`/`SharedTextureHostExport`/`SharedTextureLease`），把 GPU 帧从 Host 传送到展示文档，不经 JS 复制像素。

## 工作区与环境（0.4.0）

`workspace` 存储域（默认 `<DSH_HOME>/storages/workspace.json`）升到版本 3：工作区记录含 `title`、`defaultEnvironmentId` 和 `sessionIds`，不再自带目录；`defaultEnvironmentId` 指向的默认环境持有一组有序资源 `{ kind: 'dir', path }`（每个是本机目录，第一个为主目录，新会话从此开始）。`Workspace.path` 与 `Workspace.status()` 已移除：读取主目录用 `ctx.workspaceRegistry.environments.mainDirectory(workspace.defaultEnvironmentId)`，替换资源用 `environments.setResources(id, resources)`；`registry.create(path)` 与 `registry.resolveByPath(path)` 返回默认环境主目录匹配的第一个工作区（多个工作区可共享同一目录）。`attachSession` 不再比对会话头 `cwd`，任何已存在会话都可加入（已被其他工作区记账的以 `WorkspaceSessionOwnedError` 拒绝）。属于某工作区的会话在第一轮开始时写入 `environment/change` 事件；更早版本会以 `version-mismatch` 拒绝新文件，回退前需备份 `workspace.json` 与 `schedule.json`。Web 的 `workspace/follow` 流与 `WorkspaceView`/`WorkspaceBaseline` 携带 `defaultEnvironmentId` 与 `environments`，增量新增 `environment`/`environmentRemoved`；Remote 新增 `workspace/updateEnvironment` 与 `workspace/checkResources`；界面用「编辑工作区…」对话框（可改名称并添加/移除/设主目录文件夹，保存后全部会话在下一轮生效），注册 action 由 `workspace.rename` 改为 `workspace.edit`，`workspace/session-stop` 事件改收 `{ sessionIds }`。`workspace.rename` 接受与其他工作区相同的标题（`workspace/name-conflict` 已移除）。

## 会话搜索（0.4.0）

`@deepseek-ai/dsh-session-search` 定义独立的全文搜索约定 `ctx.sessionSearch`（`SessionSearchService`），不耦合 `ctx.sessionQuery`/`SessionObservation`/`ctx.sessionPersistence`；搜索六个语义字段 `title`、`prompt`、`response`、`thinking`、`tool-call`、`tool-result`（`prompt` 仅指用户发送的消息），范围可为全局或按工作区目录路径，结果带 UTF-16 高亮区间 `[start, end)`。base 与 Web 组合挂载 `session-search-sqlite` 提供方，按存储来源在 `<DSH_HOME>/cache/session-search/` 维护索引；`ctx.sessionSearch.search(query, options?)` 返回 `SessionSearchResult`，`stream(query, options)` 分批流式产出命中并以 `done` 帧（`hasMore`/`complete`）结束。侧边栏内容搜索与 `session_search`/`session_event_search` 工具都用它：工具的可选 `fields` 选择上述字段，旧的 `availability`、`event_types`、`event_surfaces`、`surfaces` 已移除；`session-query-sqlite` 的 `openAt` 不再影响搜索。Remote 端点 `session/search` 由流式 `session/searchStream` 取代（客户端用 `ctx.remote.session.searchStream(...)`，读取 `matches` 帧与 `done` 帧；remote-access 角色要改授 `session/searchStream`）。

## Forge 与变更请求（0.4.0）

`@deepseek-ai/dsh-experimental-forge` 的 `ctx.forge` 仍负责 `register`、`describe`、URL 映射、`findByHead` 与 `readiness`；对单个变更请求的调用分到六个子服务（`inject` 中要列出用到的子服务，例如 `['forge', 'forge:status', 'forge:review']`）：

| 子服务 | 方法 |
| --- | --- |
| `ctx.forge.status` | `watch`、`watchBrief`、`latest`、`refresh`、`expectChange`、`fetchChecks` |
| `ctx.forge.actions` | `markReady`、`merge`、`changeState`、`setAutoMerge`、`updateBranch`、`rerunChecks`、`requestReviews`、`reviewerCandidates` |
| `ctx.forge.code` | `diff`、`fileText`、`fileUrl`、`mergeBase`、`commits`、`compare` |
| `ctx.forge.review` | `read`（原 `readReview`）、`write`（原 `writeReview`）、`submit`（原 `submitReview`）、`viewedFiles`、`setViewed` |
| `ctx.forge.discussion` | `readDescription`、`readActivity`、`addComment` |
| `ctx.forge.viewer` | `sources`（原 `viewerSources`）、`list`（原 `listForViewer`）、`count`（原 `countForViewer`） |

`ForgeProvider` 按同名分组提供成员（必须提供 `status`/`actions`/`code`，无成员的 `review`/`discussion`/`viewer` 可省略；`status.briefs`、`actions.reviewers`、`code.history`、`review.viewed` 是嵌套分组）。`findByHead` 失败时返回 `ForgeFailure` 而非抛出；无提供方时抛 `FORGE_PROVIDER_UNAVAILABLE`。工作树选项从 forge 面板拆出到 `@deepseek-ai/dsh-experimental-worktree`（`ctx.worktrees`）与新的 `@deepseek-ai/dsh-client-ui-worktree`（`ctx.worktreeUi`）：原 `forgePanel.worktreeCleanup`/`worktreeBases`/`cancelWorktree`/`stopCreation`/`retryWorktree`/`continueInProject` 与三参数 `requestWorktree(session, from, name)` 改为 `worktreeUi` 同名方法，新会话请求记录为 `plugin:worktree/request`，投影 `forgeWorktree` → `sessionWorktree`，配置 `worktreePrefix` → `worktree.namePrefix`，slot `forge-panel.worktree` → `worktree-ui.option`/`worktree-ui.progress`。

## 模型配置与工具注册表补充

应用投屏叠加层（0.3.0-rc.5 起）：`ctx.appCastOverlays` 按注册顺序承载独立叠加层数据源，`register(source)` 返回只注销该源的 disposer；每个键只有一个所有者。客户端在 `app-cast.overlay` slot 用同键组件按顺序叠在预览视频上，不接收鼠标输入。

- 自定义 provider 配置写在 `$DSH_HOME/profiles/<profile>/cordis.patch.yml`（模型页写入的同一文件），不是 `settings.yaml`。`modelOverrides` 可改单个已安装模型，`defaultInput` 是回退能力声明，`reasoningEfforts` 可重命名等级（如 `max: xhigh`）或设 `false` 去掉内置模型的等级。
- 工具注册表改为根注册表（`ctx.tools.setRoot()`）；`ToolDefinition.host` 为 `bound`/`explicit`/`independent`，`resolveHost?` 决定工具调用落在哪台主机（配合 `change_host`/`list_host`）。`@deepseek-ai/dsh-tool-registry-native` 可设 `allow` 允许列表（`chat` 预设用 `[web_search, web_fetch]`）。
- **辅助模型（0.4.0）**：`ctx.auxiliaryModel` 由 `auxiliary-model` 行配置（`model`、`reasoningEffort`、有序 `candidates`；`model` 默认 `automatic`，依次匹配候选，默认顺序为 `deepseek-account`→`deepseek-official` 的 `deepseek-flash`，全未命中时用主模型）。基础组合为标题、时间线报告、翻译、自动审查保留独立的 `auxiliary-model-session-title`/`-timeline-report`/`-translation`/`-auto-review` 偏好行：`model` 可设 `auxiliary`（跟随共享辅助模型）、`primary`（跟随当前对话主模型）或固定 `{ provider, model }`，`reasoningEffort` 单独指定；标题与翻译未指定时用模型支持的最低推理等级，时间线与自动审查仅跟随辅助模型时继承共享等级，自动审查默认主模型。翻译的付费提供方名由 `deepseek-account`/`deepseek-official` 改为 `llm`（`bing`/`google` 不变），`deepseekTimeoutMs`/`deepseekMaxOutputTokens` 改为 `llmTimeoutMs`/`llmMaxOutputTokens`。DeepSeek 编辑器中新增模型默认同时勾选文本和图片；推理等级 `off` 行的 API 参数值可以为空。
- **压缩（0.4.0）**：`@deepseek-ai/dsh-compaction-basic` 移除 `compactionRetries`（未知键导致加载失败）；默认在检查点中用 `<recent-messages>` 引用近期对话（`quoteRatio` 0.16 与 `quoteTokens` 32768 取较小者），`retainTail: true` 才保留原始消息尾部（`retainRatio`/`retainTokens`）；压力阈值改为 `floor(min(W × thresholdRatio, W − headroomTokens))`，默认 `thresholdRatio: 0.9`、`headroomTokens: 32768`，不再扣除请求输出上限；`maxTokens` 跟随已配置的 `headroomTokens`，否则默认 `65536`。
- **其他 0.4.0 模型变化**：pi-ai 1.10/1.11 目录移除部分聊天模型、降低部分模型容量与推理档位（见升级指南）；请求图片缺省宽高上限 2000 像素（`requestImageMaxDimension` 可覆盖）；LLM 的 `MessageSourceMap` 等映射表改为合并到 `@deepseek-ai/dsh-llm/types`，不再合并到包根入口。
- **辅助模型与日志上传**：标题、时间线报告、自动审查的 DeepSeek 辅助请求可能携带待上传的会话事件与环境信息（即使主模型是本地或第三方）；由 `session-log-deepseek` 的 `enabled`（Web「设置 → 通用设置 → 数据管理 → 在使用官方模型 API 时上传 Session Log」）控制，关闭后额外日志上传停止，但各项任务仍向所选提供方发送自身输入。

## 会话导出

`@deepseek-ai/dsh-session-log-export` 为 Web 提供 `Session log` 操作和 `/export` 命令。浏览器先对 `GET /api/session.export?sessionId=<id>&includeDescendants=true` 发起预检，再下载包含当前会话、子会话和附件的 ZIP；目标位置由浏览器选择，不会写入宿主路径，也不会创建模型轮次。

该能力依赖 Connection、命令注册表、会话查询与持久化、附件服务以及逐会话原始产物后端。导出读取 JSONL 原始产物，不是 SQLite 导出；活动根会话会在读取前 flush，冷会话不需要 flush。

## 生命周期与防御性规则

- inject 是持续依赖；提供方消失时消费方应卸载，提供方恢复后再加载。
- 外部连接、定时器、watcher、子进程必须由 ctx.effect() 持有 disposer；退出时等待异步工作完全停稳。
- 异步结果的 timedOut、signal、exitCode 等独立事实要分别报告。
- 不把环境变量、凭据、可预测临时路径或未脱敏工具输出交给不可信模型内容。
- 监听器异常要隔离，不能饿死后续监听器或破坏核心分发器。
- 对可能是符号链接或 junction 的路径使用安全的 lstat 与 unlink 语义，避免递归删除跟随链接。

## 精确参考

- [架构](https://deepseek-harness.github.io/deepseek-harness/reference/)
- [Cordis 入门](https://deepseek-harness.github.io/deepseek-harness/reference/cordis-primer)
- [智能体生命周期](https://deepseek-harness.github.io/deepseek-harness/reference/agent-lifecycle)
- [工具执行流水线](https://deepseek-harness.github.io/deepseek-harness/reference/tool-execution-pipeline)
- [能力 seam](https://deepseek-harness.github.io/deepseek-harness/reference/capability-seams)
- [API Gateway](https://deepseek-harness.github.io/deepseek-harness/reference/api-gateway)
- [模型配置](https://deepseek-harness.github.io/deepseek-harness/guide/providers)
- [Session 格式状态](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/session-format-status.zh.md)
- [V3 到 V4 迁移](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/session/session-format-v3-to-v4/README.zh.md)
- [会话投影](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/session-projection)
- [会话持久化](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/persistence)
- [PTC 运行时](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/ptc-runtime)
- [用户交互](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/user-questions)
- [宿主级 Schedule](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/schedule)
- [交付物子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/deliverables.zh.md)
- [OTel 通道](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/telemetry/otel/README.zh.md)
- [升级指南（Schedule 可选 bundle，历史）](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/upgrade-guide/v0.1.7-rc.2/schedule-optional-bundle/guide.zh.md)
- [升级指南（v0.2.3 / v0.3.0 / v0.4.0 目录）](https://github.com/deepseek-ai/deepseek-harness/tree/master/docs/upgrade-guide)
- [子代理](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/subagent)
- [文件系统](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/filesystem)
- [工作区](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/workspace)
- [反馈](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/feedback.zh.md)
- [网络代理指南](https://deepseek-harness.github.io/deepseek-harness/guide/network-proxy)
- [新增 Remote API 实操手册](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/adding-a-remote-api.zh.md)
