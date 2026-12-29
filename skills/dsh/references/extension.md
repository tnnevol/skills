# 扩展开发

本文把 Cordis 教程和 cookbook 转成面向实现的步骤。代码示例只保留最小形态；具体类型、配置字段和生成目录以当前源码为准。

## 第一个插件

插件通常导出 name、可选的 inject 和 apply：

~~~ts
import type { Context } from '@deepseek-ai/cordis'

export const name = 'my-plugin'

export function apply(ctx: Context) {
  console.log('plugin loaded')
}
~~~

在本地 patch 中用绝对路径加载：

~~~yaml
- insert:
    - id: my-plugin
      name: /absolute/path/to/my-plugin.ts
~~~

然后运行：

~~~sh
pnpm dsh web --patch ./cordis.patch.yml
~~~

路径解析由 profile 目录和 Node 模块规则负责；patch 只贡献配置，不改变模块解析根。

## 生命周期与依赖

需要服务时声明 inject，框架会在服务就绪后才运行 apply：

~~~ts
export const inject = ['tools']

export function apply(ctx: Context) {
  ctx.tools.register(/* ... */)
}
~~~

由 ctx.on()、服务注册表和子插件产生的注册会自动随 fiber 卸载。定时器、网络连接和 watcher 等外部资源要使用 ctx.effect() 并返回 disposer：

~~~ts
export function apply(ctx: Context) {
  ctx.effect(() => {
    const timer = setInterval(() => {}, 5_000)
    return () => clearInterval(timer)
  })
}
~~~

需要提供能力时使用 Service 子类，并通过 TypeScript 声明合并给 Context 增加类型；消费方只依赖服务名，不导入具体实现。可选能力不要写入硬性 inject，应该在使用处通过 ctx.get() 探测。

**0.4.0 的 Cordis 变化**：关联服务键名改用 `:`（`remote:<namespace>`、`connection:authentication`、`uiSession:sessionStatus`），`inject`、`ctx.inject()`、`ctx.get()`/`set()`/`provide()`、`isolate`/`intercept` 配置键都要改；`ctx.remote.<namespace>` 属性访问不变（旧 `.` 键名当前仍兼容但不告警，后续移除）。`ctx.on()`/`ctx.once()` 的第三个参数改为 `EventOptions` 对象，例如 `ctx.on('session/event', listener, { prepend: true })`；不再接受布尔值。内置 timer 服务键改为 `std:timer`，`ctx.timer` 由 `ctx.std.timer` 取代。`agent/request-error` 被 waterfall 事件 `agent/request-finish` 取代（见下）；`agentCarrier(agent)` 由 `@deepseek-ai/dsh-scope` 的 `scopeTarget(agent, agent)` 取代（`agentEvents(ctx, agent)` 默认同目标）。

## 配置

导出同名的配置类型和 Schemastery schema，在 schema 中提供默认值和约束：

~~~ts
export interface Config {
  timeoutMs: number
}

export const Config = Schema.object({
  timeoutMs: Schema.number().default(30_000),
})

export function apply(ctx: Context, config: Config) {
  // config 已经完成校验
}
~~~

不同部署可能改变的值必须配置化，不能硬编码。无效配置应在插件加载时明确失败；配置变更会触发 HMR，旧实例的 effect 必须完整清理。

## Web 设置卡片

插件配置在 Web 中的编辑入口是**即时配置表单**，由 `Config` schema 中的 volatile 字段驱动：

1. 在插件的 `Config` schema 中用 `.volatile()` 声明可编辑字段，导出的类型写成 `Volatile<T>`；消费者在操作开始时调用 `.get()`。跨字段校验写在 `.check()` 里，由 Host 在持久化前执行。秘密字段使用 `role('secret')`，或者通过凭据引用交给 `credentials` 域。
2. 客户端通过 `ctx.configForms.get(entryId)` 获取该 Host 条目共享的快照（解析后的 `value`、继承 `base`、原始 `user`、修订号与可写性），用 `set` / `unset` 提交单个操作、`mutate` 提交原子操作列表；暂存编辑器要传入读取时的修订号，冲突时保留草稿。编辑其他插件拥有的命名空间用 `ctx.configForms.whileServed(namespaces, register)` 注册，并在 `ctx.effect` 中持有其 disposer。
3. 要在设置界面露出页面，在客户端的 `settings.section` 列表 slot 中注册条目（由 `ui-settings-general` 注册的 `settings.section.view` 工厂渲染）；插件页面还可从 `form.state` 与 `form.mutate(operations, expectedRevision)` 接收所有人提供的数据。
4. 宿主端放在 `src/`，浏览器端放在 `src/client/`，通过 `./client` 导出并在 package.json 中声明 `dsh.client`；客户端代码可使用 `import type { Context as ClientContext } from '@deepseek-ai/cordis'`，不要直接把浏览器代码塞进宿主端。浏览器半侧由客户端模块系统按裸包名那一行挂载，子路径导出的行不带半侧。

设置卡片的完整流程见[新增设置卡片](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-a-settings-card)与[设置子系统](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/settings)。

## 工具插件

工具通过 ctx.tools.register(defineTool(...)) 注册。最小约定是：

- parameters 描述模型参数，注册表会在执行前校验。
- output.schema 描述规范 JSON 结果；execute 只返回该结果，不返回面向人的内容块。
- output.render 负责模型可见内容；presentationMeta、presentCall 和 presentResult 负责可回放 UI 展示。
- execute 必须遵守 exec.signal，异常或无效返回值代表失败。
- 长任务使用 ctx.jobs.start() 和任务自己的取消信号；不要把已经发布的后台任务错误绑定到外层调用信号。
- 策略、超时、重试和审计优先放到 tools/pre-execute、tools/execute、tools/post-execute 或 tools/result，不要复制执行器。

~~~ts
export const name = 'greet-tool'
export const inject = ['tools']

export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'greet',
    description: '向指定的人问候',
    parameters: {
      name: { type: 'string', required: true },
    },
    output: {
      schema: { type: 'string' },
      render: (_args, value) => [{ type: 'text', text: value }],
    },
    async execute(args, exec) {
      exec.signal.throwIfAborted()
      return '你好，' + args.name + '！'
    },
  }))
}
~~~

工具的 PTC 模式会直接调用规范 JSON 结果，不能依赖渲染后的自然语言解析标识符。工具的展示函数必须是纯函数，不做 I/O、不读会话状态、不使用时间或随机数。

支持动态工具更新的路由可以在运行期间添加或移除工具。更新必须由运行时能力决定，并追加可回放的工具更新事件；后续请求重建工具 schema，客户端可将准备、开始和结果阶段作为展示状态。不要只更新实时注册表或 UI，因为恢复和缓存边界需要读取持久事实。

基于 `dsh-base` 的 profile 默认文件工具是 `read`、`write` 和 `edit`；`str_replace_editor` 不是默认工具，必须通过 profile、home 或逐次调用 patch 显式插入。**0.2.3-alpha.3 起 `tool-fs.applyPatch` 默认取 `edit` 的值**，因此 `edit` 开启时模型也会看到 `apply_patch`（`minimal` 与 `sdk-minimal` 设了 `edit: false`，不提供）；要禁用 `apply_patch` 在 `tool-fs` 行设 `applyPatch: false`，关闭 `edit` 但仍要它则设 `applyPatch: true`。

**0.2.3-alpha.3 工具执行器改为根注册表**：`@deepseek-ai/dsh-tool-registry-native`/`-ptc` 取代 `@deepseek-ai/dsh-tool-executor-native`/`-ptc`，`ctx.tools.setRoot(registry)` 取代 `setExecutor()`；`register(tool, { when })`、`resolve()`、`executable()`、`definitions()`、`schemas()`、`createRunCodeTool()` 已移除。按 Agent 提供工具改为引入 `AgentToolRegistry` 并调用 `set(agent, names)`；步骤在模型请求前用 `ctx.tools.getAll(agent)` 捕获为 `ToolStep`；策略中用 `exec.definition` 而不是 `ctx.tools.get(exec.name, exec.agent)`；工具提示词段放 `ToolDefinition.guidance`；自定义根注册表实现 `ToolRegistry`（`register`/`include`/`get`/`getAll`，无 `execute`）。用户要求接收文件时，使用 `present` 声明已存在且可由 Session 文件系统访问的路径；交付只保存路径和说明，不复制文件内容。**0.4.0 起 `@deepseek-ai/dsh-agent-tool-presentation` 选择器已移除**：自定义 preset/profile 直接声明 `@deepseek-ai/dsh-tool-registry-native` 或 `@deepseek-ai/dsh-tool-registry-ptc`（原 `config.mode` 选对应包与宿主配置项 id，删除 `config.mode`，不要插入第二个根注册表）；`@deepseek-ai/dsh-tool-registry-native` 支持 `allow` 允许列表；`ctx.agents.register()` 已移除，测试用 `@deepseek-ai/dsh-agent-loop-testkit` 的 `registerTestAgent(ctx, agent)`。

## 模型适配器

实现 LlmAdapter 的 stream()，在 ctx.llm 注册提供方路由。必须遵守：

- usage 在 finish 之前发出，finish 之后不再发出内容。
- 工具调用参数以原始 JSON 字符串和 argumentsDelta 分片传递。
- 按首次出现顺序分配 block index，同一 block 后续分片复用该索引。
- 传递 options.signal；不支持的生成字段抛出带稳定错误码的 `LlmError`。`LlmError` 构造函数的 `code` 只接受内置值（`LLM_FAILURE_CODES` 的键或 `HTTP_<status>`）；自定义 code 要用 `LlmError.fromFailure({ message, code, ...facts }, { cause })`，否则 TypeScript 无法编译。重新抛出流中收到的失败时用 `LlmError.fromFailure(finish.failure)`。
- 不支持的生成选项使用稳定的 `UNSUPPORTED_OPTION` 错误码；模型路由应通过 `resolveModel` 等当前适配器约定解析，不要仅凭 provider 和 model 名称猜测能力。
- 传输或协议故障抛出异常；提供方带内失败以 finish { kind: 'error' | 'aborted' } 结束，并保持消费方可区分。
- 后续请求所需的响应 ID、签名等原生状态放入最小可回放的 `finish.replayState`。如果适配器返回 `ReplayEnvelope`，要让 envelope 的 blocks 与已组装的响应 blocks 一一对应，并在裁剪响应时同步裁剪 replay state；不要仅凭 provider 和 model 名称猜测恢复状态。

密钥使用 Cordis 配置和环境变量回退，不要自行读取约定的密钥文件。

模型目录发现由适配器按协议实现：`openai-completions` 和 `openai-responses` 请求带 bearer 鉴权的 `{baseURL}/models`，`anthropic-messages` 请求 `/v1/models?limit=1000`，使用 `x-api-key` 与 `anthropic-version: 2023-06-01`。已安装目录提供方不发网络请求；只有目录未描述的自定义路由才探测端点。Anthropic 的列表地址应规范化末尾的 `/v1`，但模型请求仍保留配置中的 `baseURL`。解析器应同时兼容标准 `data` 数组和 `models` 对象映射，并规范化模型 ID、名称、上下文长度和最大输出；配置 headers 要参与发现，新填写的密钥优先，Anthropic 不跟随 `has_more`。探测结果只供用户采纳，持久事实是 profile 的 `cordis.patch.yml`（或插件配置）中的模型列表。账号路由与 API key 路由共用 `ModelListingConfig`（列表加载超时、刷新年龄、`modelOverrides`），因此「跟随官方发布列表」的行为对两种路由一致；`llm-deepseek-account` 不再依赖 `timeout` 包自行控制截止时间。

自定义提供方声明在 `$DSH_HOME/profiles/<profile>/cordis.patch.yml` 的 `llm-pi-ai`（或对应适配器）配置中，包含 `api`、`baseURL` 和非空 `models`（不是旧文档里的 `settings.yaml`）；用 `input` 声明图片能力，`defaultInput` 作回退声明，`reasoningEfforts` 声明或重命名推理等级（可设 `false` 去掉内置模型的等级），`compat` 调整系统消息角色、输出上限字段和思考参数。设置变更会在下一个请求生效；配置错误的提供方应保留可编辑诊断，并在实际模型请求前以稳定错误码失败。部署方可通过 `$DSH_HOME/cordis.patch.yml` 的 home patch 为全机 profile 提供 provider。**0.4.0 起**：DeepSeek 编辑器新增模型默认同时勾选文本和图片；推理等级 `off` 行的 API 参数值可留空（端点需要某值关闭思考时再填）；pi-ai 请求图片缺省宽高上限 2000 像素，可在路由配置用 `requestImageMaxDimension` 覆盖；LLM 的 `MessageSourceMap`/`ContentBlockMap`/`FinishReasonMap`/`ModelModalityMap` 改为在 `@deepseek-ai/dsh-llm/types` 上合并声明，不再合并到包根入口（Host 函数仍从 `@deepseek-ai/dsh-llm` 导入）。pi-ai 1.10/1.11 目录变动会移除部分模型并调低部分容量/档位，显式 `models` 若只含被移除的 ID 会失去目录默认值。

**辅助模型（0.4.0）**：不得把标题、时间线、翻译、自动审查的模型直接写死在代码里；使用 `auxiliary-model` 行的共享配置（`model` 默认 `automatic`，按 `candidates` 依次查询）和 `auxiliary-model-<任务>` 偏好行（`session-title`/`timeline-report`/`translation`/`auto-review`），或通过 `ctx.auxiliaryModel` 的 `AuxiliaryModel.bindSlot`/`register` 为自定义任务声明绑定；调用方用 `slot.resolve(primary, signal)` 得到 `route` 与 `configure` 再传 `ctx.llm.prepareCall`。翻译的付费提供方名改为 `llm`（原 `deepseek-account`/`deepseek-official`），`deepseekTimeoutMs`/`deepseekMaxOutputTokens` 改为 `llmTimeoutMs`/`llmMaxOutputTokens`。

## 会话格式迁移

当前写入格式由 `SESSION_FORMAT_VERSION` 标识为 V4。新增格式时创建一个相邻迁移包；现有 V3→V4 迁移由 `@deepseek-ai/dsh-session-format-v3-to-v4` 提供。同步更新 `session-format-catalog`、定稿/发布状态记录和对应 schema，并分别覆盖迁移、当前准入、拒绝和原生重新打开测试；不要直接修改已发布会话文件。

迁移必须保持事件顺序、时间和历史请求含义，只在规范要求的位置插入节点或重映射已审计引用。JSONL provider 会从最高规范 generation 读取，写 open 在源文件旁排他发布最终版本命名的后继；源 generation 不重命名、不替换、不删除，未来格式应以 `SessionFormatUnsupportedError` 明确拒绝。

## 图片附件

需要支持用户图片或模型图片输出时，使用 `ctx.attachments` 的 `validateImage`、`admitEncodedImages`、`saveImage`、`saveImages`、`readImage`、`readImageRequest` 和 `imageHostPath`。`saveImages` 必须先校验整个批次，再开始写入；只有持久化成功后才能追加所属会话事件。协议边界的 `EncodedImageAttachment` 可以使用规范 Base64，但会话和模型只保存 `ImageAttachmentRef` 及其 `ImageBlock` 元数据，不要保存浏览器对象 URL、提供方 URL 或未经抽象的路径。

`readImageRequest` 用明确的像素和字节策略生成确定性的模型请求版本；`imageHostPath` 只返回附件提供方持有的宿主位置，调用方仍须确认当前执行文件系统能够读取该位置。图片规范化与批量限制以源项目 `docs/subsystems/attachment.zh.md` 为准。

通用文件也由 `ctx.attachments` 持久化：按字节原样保存，不设图片格式限制，事件只保存不透明引用、文件名、字节数和摘要。浏览器上传使用 `ctx.fileUpload` 或 `ctx.fileUploads`，凭证按 Session 绑定，在 prompt 接纳时消费；流式上传应支持背压、进度和取消，且请求体只能消费一次。

## Agent 创建、事件与配置的 0.4.0 变化

- **Agent 创建**：`ctx.agentLoop.create()` 已移除；插件在 `inject` 中加入 `agents`，用 `ctx.agents.create({ sessionId?, agentOptions?, meta? })` 取得调用方持有的 `AgentHandle`（`handle.agent` 访问 Agent，`await handle.dispose()` 释放），可省略 `sessionId` 启动空白 Session。`createFromData(data, options?)` 接管新建、导入或 fork 得到的可写数据；`resume({ resumeSessionId, agentOptions?, setup?, signal? })` 重新打开已存储的 Session 并发出 `resume` 通知。工厂实现统一为 `AgentFactory.start(ownerCtx, request: AgentStartRequest)`（按 `request.kind` 的 `create`/`data`/`resume` 分支，`data` 分支接管 `request.data`）；`ctx.agents.create()` 不再接受非空 `seed`/`inheritedEventCount`/`parentSource`/`meta.isSeeded: true`（抛 `AGENT_INVALID_OPTIONS`）。`setup(agentCtx, agent)` 在 `session/created` 之后、Agent 注册之前执行，可返回同步提交函数，失败会清理已建作用域与 Session。`ctx.agents.register()` 已移除（测试用 `registerTestAgent`）。
- **事件与作用域**：`agent/request-error` 移除，改监听 waterfall 事件 `agent/request-finish`（`reason: FinishReason`，失败时 `reason.failure` 为失败信息；`config` 替代 `provider`；`RequestFinishAction` 的 `{ kind: 'retry', beforeResend? }` 可重发包括成功在内的任何一次尝试；不处理的结束原因要返回 `next()`）；`agentCarrier(agent)` 由 `scopeTarget(agent, agent)` 取代。
- **后台任务**：`JobRegistry` 新增抽象方法 `detach(id, caller?)`，`JobEvent` 新增 `'detached'` 分支；前台 shell 调用以 `attached: true` 注册，转入后台名册前不出现在 `job.list`/`job_list`。
- **压缩**：`@deepseek-ai/dsh-compaction-basic` 拒绝 `compactionRetries`；默认在检查点中以 `<recent-messages>` 引用近期对话（`quoteRatio` 0.16、`quoteTokens` 32768，较小者生效），`retainTail: true` 才保留原始尾部（`retainRatio`/`retainTokens`）；压力阈值默认 `thresholdRatio: 0.9`、`headroomTokens: 32768`，不再扣除请求输出上限；`maxTokens` 跟随已配置 `headroomTokens`，否则默认 65536。
- **凭据**：`credentials` 条目在 `web`/`acp`/`sdk`/`sdk-preset` 等 profile 中启动必需（失败即退出 1）；`$DSH_HOME/.credentials.yaml` 无效、版本不支持、条目不合规或权限超出属主都会拒绝激活，可在 patch 禁用该条目。
- **工作区**：工作区拥有默认环境（目录资源），`Workspace.path` 与 `Workspace.status()` 已移除，用 `ctx.workspaceRegistry.environments.mainDirectory(id)` 取主目录、`setResources(id, resources)` 改资源；`schedule` 与 `workspace` 存储域都升到 v3，Schedule/Webhook 用 `workspaceId` 指定工作区；`workspace/session-stop` 事件接收 `{ sessionIds }`。详见[架构与运行时](architecture.md)。

## 子代理与后台任务

子代理是可选能力接缝，不属于智能体循环。使用前先检查 `ctx.subagents` 已注册的提供方和 `SubagentCapabilities`，再按需求选择一次性启动或可继续的后台子代理；可继续子代理以持久会话和激活状态承载后续消息，不要自行再造一套队列或任务包装层。`subagentCatalog` 投影用于按父会话事件顺序发现子级，不会为了列举而激活它们。

`SubagentCapabilities.agentOptions` 为真时，`SubagentStartRequest.agentOptions` 才能覆盖 provider、model、reasoningEffort 和 token 限制；in-process 提供方在父配置上合并，SDK 提供方在默认值上合并，ACP、Codex 和 Claude Code 提供方会拒绝这些选项。当前提供方包名包括 `@deepseek-ai/dsh-subagent-spawn-in-process`、`@deepseek-ai/dsh-subagent-fork-in-process`、`@deepseek-ai/dsh-subagent-acp`、`@deepseek-ai/dsh-subagent-codex`、`@deepseek-ai/dsh-subagent-claude-code` 和 `@deepseek-ai/dsh-subagent-dsh-sdk`。**0.4.0 起**：子代理不再支持 `outputSchema`、`SubagentResult.structured` 与 `structured_output` 工具，读 `result.output` 前先检查 `stopReason`；`parentAgentOptionsForDelegation` 已移除，改用 `parent.model.current()` 读取当前模型选择、`parent.options.maxTokens` 读取输出上限，子配置用 `resolveChildAgentOptions(parent, requested, childDepth)`；进程内 fork 继承父级已记录的全部事件（执行中步骤除外，可能含排队输入），继承到 `turn/start` 后预设锁定，需独立预设用 `provider: 'spawn'`。

生产 dsh 默认不安装 Codex 或 Claude Code 提供方，需要在 profile 中独立安装 `@deepseek-ai/dsh-subagent-codex` 或 `@deepseek-ai/dsh-subagent-claude-code`，并在宿主组合中挂载一次。添加、移除或更新 Bundle 后必须重启 profile；新 Agent 还要在复制出的 Preset 中启用对应工具行。所有子代理操作都要检查父子关系、权限、取消信号和清理时机。`sendMessage()` 只允许相邻的在线 parent/child，调用方取消只影响收件箱接纳前的操作。**`list_agents` 结果自 0.2.2-rc.5 起为 `{ running, limit, agents }`** 而不是数组；`interrupt_agent` 默认关闭（base 与 standard/cordis/ptc preset 设 `config.interrupt: false`，恢复方法见「智能体团队」段）。

## 文件引用与 `@file`

需要在 Web 或终端中提供文件补全时，挂载 `@deepseek-ai/dsh-file-reference` 以及与实际 `read` 工具使用同一命名空间的提供方。常用本地提供方是 `@deepseek-ai/dsh-file-reference-local`。

`ctx.fileReferences.list(agent, query, signal)` 只返回路径候选；选中后插入 `@path` 或 `@"path with spaces"`，不会读取或附带文件内容。模型必须通过生效的 `read` 工具查看文件；提供方若与工具命名空间不一致，补全将不能代表模型实际可访问的路径。

## 文件交付与工作区文件

需要让模型把文件交给用户时，挂载 `@deepseek-ai/dsh-tool-present`。文件创建或修改成功后调用 `present`，使用 `files: [{ path, description? }]` 声明 1–4 个重点文件；文件必须是 Session 文件系统可访问的普通文件。失败的工具结果、目录、末端符号链接或不可访问路径不会产生交付事件。交付声明只保存路径和说明，文件内容仍由当前 Session 文件系统拥有。

需要记录每轮文件改动时，挂载 `@deepseek-ai/dsh-workspace-changes`。它在轮次开始和结束时使用 git 快照及文件工具捕获，追加 `workspace/changes` 事件；`ctx.workspaceChanges.summary()` 与 `diff()` 只在当前 Host/Session 存活期间可读，不会把完整文件内容放进模型上下文。

需要为 Web 提供文件预览、目录列举或变化观察时，使用 `@deepseek-ai/dsh-api-workspace-files`。其 `read` 是有界 UTF-8 行窗口，`readBytes` 是有界原始字节窗口，`readAll` 与 `readRelated` 受完整文件大小限制；`stat` 只返回元数据，`list` 与 `changes` 限定在 Session 工作区。所有 Remote 请求都要携带 Session 身份，不能让浏览器直接访问宿主路径。**0.4.0 起**六个 `workspaceFiles` RPC 改收 `(sessionId, { path, hostId? }, ...)` 并要求绝对 `path`（相对 `readBytes` 传绝对 `options.baseFile` 时除外）；`WorkspaceFileScope.roots` 取代 `workspaceRoot`（`{ host, rootDir }` 列表）；`FileAddress` 可带 `hostId`（`?host=<hostId>`）；`officeKit.render` 与 `officePreview.open` 要求绝对路径与含本机根的 scope。`@deepseek-ai/dsh-api-session-controller/client/directories` 入口已移除：用 `session.workingDirectory()`、`session.executionWorkingDirectory()` 或 `useProjection('workingDirectoryHost')`。

需要让浏览器上传文件时，使用 `@deepseek-ai/dsh-client-file-upload` 的 `ctx.fileUpload.upload(sessionId, body, name, signal, onProgress)`；Host 侧通过 `ctx.fileUploads` 接收流并生成暂存凭证。上传凭证必须绑定接收方 Session，并在 prompt 或命令接纳时消费，不能跨 Session 复用。

## 宿主端 Remote 与客户端适配

需要把宿主端能力提供给浏览器时，在宿主服务或控制器上使用 `@Remote`、`@RemoteScope` 声明方法，让 Typert 生成客户端投影；客户端通过 `ctx.remote` 或 `agentCtx.remote` 调用，不要自行拼接 HTTP 请求。Connection 负责认证、连接代际、请求相关性和流式载荷，Gateway 负责分发、取消、逻辑流与转发事件。

### 新增 Remote API

按当前实操手册分五步实现：

1. 宿主端服务继承 `TypertRemoteService`，绑定服务键与命名空间，用 `@Remote` 暴露方法；lookup 对象只能占顶层参数，协作式取消的 `signal: AbortSignal` 放在最后。
2. 用一个 `RemoteError` 表达跨传输协议失败，通过 TypeScript 声明合并把 `<domain>/<reason>` 加入 `RemoteErrorDetailsMap`。直接抛出业务域错误；只有需要把任意提供方异常归一化时才捕获并保留 `cause`。`gateway/bad-request`、`gateway/cancelled` 和 `gateway/internal` 已由基础设施提供，不要重复声明。
3. 在 Loader 入口包中注册生成入口，维护 `./typert` 与 `./remote` 导出；签名、错误码、命名空间或导出名改变后运行 `pnpm run build:lib`。
4. 客户端调用方在 `inject` 中同时声明 `remote` 与 `remote:<namespace>`（0.4.0 起关联服务键用 `:`），直接调用 `ctx.remote.<namespace>.<method>()`。返回值是 `RemoteResult<T>`，按 `result.ok` 和 `error.code` 分支；不要手写客户端方法签名、不要窄化成 `Pick`、不要用 `instanceof` 判断远程失败。需要向上层转成异常时抛出 `result.error`，捕获时用 `isRemoteFailure` 区分 Remote 失败和本地缺陷。
5. 宿主端测试用 `remoteErrorOf` 检查 `code` 和 `details`，客户端测试用 `@deepseek-ai/dsh-client-test-runtime` 提供的 `RemoteError` 与 `TestRemote`。固定宿主信息通过 `ctx.remote.$host` 读取；取消一元调用时检查 `gateway/cancelled` 错误分支。

完整步骤和示例见[新增 Remote API 实操手册](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/adding-a-remote-api.zh.md)与[API Gateway 参考](https://deepseek-harness.github.io/deepseek-harness/reference/api-gateway)。

设置控制器的远程读取必须使用 `redactSecrets: true`。配置写入优先使用 settings service 的 `update`、`replace` 或带 `expectedRevision` 的 `mutate`；打开设置文档和用户 preset 目录时使用 `openSettingsDocument`、`openAgentPresetDirectory`，这两个方法不接受浏览器传入的宿主路径。

## 用户反馈

`@deepseek-ai/dsh-command-feedback` 提供 Web `/feedback` 命令和 `sessionFeedback` Remote；`@deepseek-ai/dsh-message-feedback` 为已完成的 assistant 消息提供 `list`、`put`、`delete`。两类反馈都写入权威 Session 日志，不进入模型历史，也不启动模型工作。消息反馈必须以 `ifVersion` 进行乐观并发校验；空白备注、过长备注、过期版本和不存在的目标应返回稳定业务错误。**0.2.3-alpha.4 起消息反馈只接受活跃 Session**（冷反馈写入、冷读取、`feedback/committed` 事件与冷遥测上传已移除）。

## 会话持久化提供方

实现持久化后端时接入 `ctx.sessionPersistence`，提供 `create()`、`open()`、`stat()` 和 `list()`，并让 `create()` 或 `open(id, 'write')` 返回 `SessionHandle`。消费方通过句柄的 `read()`、`append()`、`flush()` 和 `close()` 操作日志；不要再设计按会话编号直接 `append/load` 的旁路接口。

只有通过句柄获取的会话才会持久化。写句柄需要提供进程内单写者保护，读句柄拒绝修改，`append()` 允许尽力写入而 `flush()` 提供耐久屏障，`close()` 需要等待待写内容并保持幂等。当前随附实现为 `dsh-session-persistence-jsonl`，默认使用 `.jsonl.zstd` 追加文件；实现或替换提供方时应覆盖句柄契约、并发写入、刷盘、关闭和崩溃恢复测试。**0.2.3-alpha.4 起应用层会话数据走 `ctx.sessionData`**（`@deepseek-ai/dsh-session-data` 库定义抽象服务，`@deepseek-ai/dsh-session-data-persisted` 插件作 provider，经已挂载的持久化后端存储每个打开 Session 的事件）；`@deepseek-ai/dsh-session` 不再是插件（只保留事件与 surface 定义的库），`@deepseek-ai/dsh-session-store` 是提供 `ctx.sessions` 的插件。`ArraySessionData` / `ReadonlyArraySessionData` 构造函数需传创建它的 `sessionData` 服务作第二个参数；服务实例过期后 `create`/`open`/`fork` 以 `SESSION_DATA_SERVICE_UNAVAILABLE` 拒绝。**0.4.0 起**：`SessionPersistence` 增加两个抽象成员——`capabilities()`（返回 `{ delete: boolean }`）与 `reserveDeletion(id, options?)`（返回带 `delete()`、`release()` 的 `SessionDeletionReservation`）；JSONL 支持删除，SQLite 报告 `delete: false`。`create(header, { parentSource })` 的 `parentSource` 为 `{ sessionId, endSeq, continuation }`，`continuation` 是子会话自有事件（从 `endSeq` 起），继承前缀由后端从父会话已存储日志读取；`ctx.agents.create` 的 `parentSource` 仍为 `{ sessionId, endSeq }`。`SessionPersistence.create` 在父会话不存在或过短时以 `SessionPersistenceNotFoundError` / `SESSION_FORK_PREFIX_NOT_PERSISTED` 拒绝。

## PTC 运行时

使用 `@deepseek-ai/dsh-ptc-runtime` 为 PTC 模式或工作流提供执行 seam。调用方先用 `ctx.ptcRuntime.resolve()` 校验程序、绑定、cwd、超时和沙箱能力，再调用 `run()`；结果返回 JSON 值、按通道有序的日志或结构化错误。运行时不拥有工具或 Session 语义，Node 后端在受管进程中执行，Python 后端是实验性选择。绑定全局名和错误类名必须满足可移植标识符规则，并避开后端保留槽位。**0.4.0 起 Node PTC 始终使用严格模式 `scoped-repl`**（`executionMode`、`scriptPersistence`、`replScoped` 与 `./configuration` 已移除，非默认值被拒绝/原默认值作为无效果值静默接受）：顶层绑定延续到后续调用取决于是否传入 `PtcRunRequest.stateOwner`——`run_code` 在常规策略调用中传 Agent（每个存活所有者常驻一个进程，默认 512 MiB V8 堆上限、无空闲过期回收），一次性沙箱提权与共享活动 PTC 运行时下的嵌套调用省略它并用临时进程；顶层 `return` 被拒绝，最后一条顶层表达式语句是完成值。`CuaAccess.ptcConfiguration()` 只返回 `{ persistent }`，不再有 `writable`。PTC 的 `run_code` 由 `PtcToolRegistry` 提供，`createRunCodeTool()` 与 `RunCodeConfig` 已移除。

## 用户问题与 Schedule

需要暂停等待人类决定时使用 `ctx.userQuestions.ask()`；带 `agent` 的请求必须来自精确的运行时根 Agent，委托子 Agent 不能等待 Web answerer。`plan-review` 只改变呈现，不改变答案结构。需要前台限时等待时使用 `askTimed()`（或把 `ask_user_question` 插件配置为 `mode: 'timed'`，默认 120 秒，调用级 `timeout: -1` 表示无限期）：超时返回 `{ pending: true, callId }` 而不是空答案，Client 可通过 `attachWait` 流接手剩余时长；迟到回复经 `answer` Remote 排队为 `user-question-reply` 来源的用户消息，重复排队返回 `REPLY_QUEUED`，批次不匹配返回 `BAD_ANSWER`。0.3.0-rc.5 起阻塞式 `ask()` 也可带 `timeoutMs`（1–2147483647 的整数，与 `wait` 互斥）：Host 在事件中给出 `timeout.id`，所有者可用 `watchTimeout` 观察剩余时长（观察或断连不暂停计时）或 `holdTimeout` 永久取消超时，到期以 `ASK_TIMED_OUT` 拒绝、Turn 不受影响。Schedule 是宿主级能力，模型通过 `schedule_create`、`schedule_list`、`schedule_view` 和 `schedule_edit` 管理绑定原始 Session 的提醒（`schedule_update`/`schedule_delete` 在 0.2.2 已改名）；随发行版 Web 组合已内置 `schedule` 与 `ui-schedule` 行（`standard`/`cordis`/`ptc` preset 声明工具，`minimal`/`chat` 不声明），旧可选 bundle `@deepseek-ai/dsh-experimental-schedule-bundle` 已移除。0.4.0 起新会话目标用 `create.workspaceId` 指定工作区（`schedule` 存储域升到 v3），`create.cwd` 只表示不属于任何工作区的会话，两者至多其一；工作区删除后指向它的任务每次投递失败（`workspace/not-found`）。

## OTel 上报通道

需要发送产品埋点或 Session 事件时，从 `ctx.otel` 创建独立通道：`createEventReporter(options)` 用 SDK 按条数聚合普通事件，`createSessionLogReporter(options)` 把每条完整事件作为一个记录，未压缩请求不超过 4,000,000 字节。选项显式提供 endpoint、scope、resource attributes、队列设置和诊断回调；header 显式提供，服务不附加 channel header，也不继承环境授权。把通道的 `shutdown(signal)` 注册到调用方 Cordis fiber，并用配置期限约束清空过程；调用方卸载后不得继续保留通道。调用方拥有授权、脱敏和字段选择责任，仅挂载服务不会采集数据。

## 智能体团队

需要多个可继续的成员共享任务板时，使用随 base 组合提供的 `@deepseek-ai/dsh-agent-team` 与 `@deepseek-ai/dsh-tool-agent-team`（rc.2 起由 experimental 转正，不再需要显式安装）。通过 `ctx.agentTeams` 使用 `createTask`、`getTask`、`listTasks`、`updateTask` 等任务板 API；任务快照由根 Session 持久化，更新必须携带预期 `revision`，`writeScopes` 只是提示性范围而不是锁。

分工要点：**只有四个任务板工具**属于 Team（`team_task_create` / `team_task_get` / `team_task_list` / `team_task_update`）。成员创建、列举、消息、等待和中断由标准 subagent 控制工具提供（`@deepseek-ai/dsh-tool-subagent-control`：`list_agents`、`send_message`、`wait_agent`、`interrupt_agent`），不受 Team 模式影响。Team 模式只额外增加任务板指导。

**`interrupt_agent` 默认关闭**：base 组合与 Web 的 `standard`/`cordis`/`ptc` preset 为其 `tool-subagent-control` 行设置 `config.interrupt: false`（插件自身默认仍为 `true`）。恢复方式：base 派生 profile 在 `cordis.patch.yml` 追加 `- id: tool-subagent-control` 与 `config: { interrupt: true }`；Web/desktop 必须 patch 对应 `preset-<name>` 声明行的完整 `config`（顶层 patch 到 `tool-subagent-control` 无效）。重启后新建 Session 生效，已有 Session 保留原 preset 修订。消息、发现、收件箱等待和 subagent 服务的中断 API 不受影响。

Team 模式按根 Session 选择（`agentTeam.enabled`，新 Session 默认关闭），后代共享；Web 在模型与推理等级菜单提供开关，`/team on`、`/team off` 已移除。客户端插件消费者把 `TeamActionProps` 换成 `TeamBoardProps`，任务内容注册到 `conversation.session.header.actions.subagent.footer`。0.4.0 起模型菜单的团队开关同时写入新根 Session 的默认值 `agent-team.defaultEnabled`；`TeamService.Config(raw).defaultEnabled` 是实时引用（`resolved.defaultEnabled.get()` 读取）。

## Web 客户端对话节点

需要新增 Web 对话业务节点时：

1. 先设计可以持久化和回放的事件族。
2. 实现 ConversationNodeDefinition 和类型化 Chat payload。
3. 只在节点 start 阶段读取较早的业务上下文。
4. 区分持久日志、实时通知和页面重连时的回放路径。
5. 验证回放、分页、渲染和旧日志兼容性。

不要把一次性 UI 状态偷偷放进模型规范结果或只存在浏览器内存中。

## 发布为 profile 插件

先确认需求是本地 --patch 试验，还是可安装的 workspace 包：

1. 新包放入正确的 packages/<aggregate>/ 目录，只进入 Host 或 Client 一个 aggregate。
2. 配置 package.json、tsconfig、入口导出和包 README。
3. 组合包在 manifest 中声明 dsh.bundle.patch；profile 通过 dsh.profile.bundles 声明组合层。
4. 运行 pnpm dsh plugin --profile <name> add <package> 安装并验证组合层。
5. 使用 dsh --profile <name> --dump-config 确认 patch 顺序、依赖和命令行表达式。

随包可选 bundle（`packages/boot/app-boot` 的 `OPTIONAL_BUNDLES`）是安装的运行时依赖：声明 `dsh.bundle.patch`、`icon` 和 `./locale/*.json` 显示元数据，不被随附模板选中，由插件管理页在「官方」分组以默认关闭提供；纯配置 bundle 的 patch 即运行时内容，可发布空模块入口。新增 vendored 包时，先阅读 vendor/README.md 和对应 cookbook；除源码、路径映射、Host 引用外，还要维护 vendor manifest。

## 客户端 Slots 与「更多」菜单

Slot 是 Web Client 的类型化 React 组合点：`SlotMap` 在编译期声明 key、cardinality（基数）、scope、owner props、keyed props 与可选的 slot 级 inject face；运行时由拥有该渲染位置的组件在 `children` 中给出对应条目。要求某个 slot 只在特定上下文出现时，用 scope 而不是在组件里判断。**0.2.3-alpha.3 起 Web 与 Desktop 客户端运行 React 19**（共享模块表提供 `react`/`react-dom` `^19.3.1`，插件需与之对齐并删除自带 React 副本，`ReactDOM.render`、`findDOMNode`、字符串 ref、`defaultProps` 等已移除）；手工构造 Slot props 时必须提供 `useTheme`、响应式钩子和文档钩子；`theme-standard-prop`、`responsive-standard-props`、`list-item-roots`、`hoc-slot-children-outlet`、`slot-class-name-props` 等升级指南列明了具体的 props 变化。

`plugins.add.actions` 是 root 作用域的 list，在添加插件菜单的安装项之后提供 `MenuItemButton` 行；owner 提供 `onDismiss()`，用于开始动作前关闭菜单。

rc.3 起另有三个 root 作用域的 list 槽位，用于在已有内容之后追加「更多」菜单行：

| slot | 位置 |
| --- | --- |
| `sidebar.panellist.actions` | 左侧栏面板行之后 |
| `conversation.session.header.views.actions` | 会话头部 View 标签之后 |
| `sidebar.right.tab.guide.actions` | 右侧栏引导卡片之后 |

区域只在对应 list 有注册项时才绘制「更多」按钮与菜单，并传入可自定义的入口、其 Pin 状态、`onOpen`、`onPinnedChange` 与 `onDismiss`。面板和 View 入口另有可选的 `active` 状态标识当前选中项，**该状态与 Pin 状态相互独立**。各区域在内存中维护已收起的入口 id，因此收起状态不跨重启持久化。产品内置的菜单行由 `client-ui-entry-customization` 注册，可作为写法参考。

**0.4.0 的客户端组合变更**：`@deepseek-ai/dsh-client-ui-commands` 从 `@deepseek-ai/dsh-client-commands/client` 导入服务定义，自定义 Web 组合需在 `ui-commands` 之前加载 `client-commands` 行；`@deepseek-ai/dsh-client-ui-input-trigger` 只显示候选菜单，自定义组合还需挂载 `@deepseek-ai/dsh-client-input-trigger`（从 `/client` 导入 `InputTriggerService`/`InputTriggerController`）；`ui-sidebar-documentpreview` 的 `newFilePreview` 字段不再生效（代码预览固定只读 CodeMirror，相关设置开关移除，自定义插件名册需挂载 `@deepseek-ai/dsh-client-ui-code-viewer`）；`conversation.view` 的滚动标记写在最近的 `[data-conversation-scroll]` 滚动区域上（`data-conversation-composer-overlay` 移除，改用 CSS 让 View 延伸到输入框下方）；Chat 正文消息列重置 `--dsh-chat-content-width` 与 `--dsh-composer-card-max-width`，正文内的宽度改用 `100%` 或 `--dsh-chat-bubble-max-width`。工作区界面用编辑工作区对话框取代重命名对话框：`UiWorkspace.renameWorkspace` 移除，新增 `editProject(workspaceId)`，action `workspace.rename` → `workspace.edit`，`workspace.dialogs.directoryFlow` 为第四个目录选择 slot。`ctx.workspaceRegistry` 的工作区拥有环境而非路径（`Workspace.path`/`status()` 已移除），`WorkspaceView`/`WorkspaceBaseline` 新增 `defaultEnvironmentId` 与 `environments`，`IWorkspaces` 新增 `environments`、`updateEnvironment(environmentId, resources)`、`unavailableDirectories`、`checkResources(resources)`，`workspace/follow` 增量新增 `environment`/`environmentRemoved`；`workspace/session-stop` 事件改收 `{ sessionIds }`。

## 测试与文档

- 注册表扩展至少覆盖卸载、HMR 和重复注册错误。
- 影响模型、协议或用户界面的改动要通过真实组合入口测试；仅手动构造 Context 不够。
- 会话和 UI 行为变化要增加或更新无密钥快照；需要真实服务时再运行带密钥 e2e。
- 测试必须验证外部结果、持久日志或文件，不要只检查 agent 自己的文字描述。
- 文档写当前状态，避免把历史决策写成运行规则；中英文文档保持配对，生成目录不要手工改。

## 对应源文档

- [第一个插件](https://deepseek-harness.github.io/deepseek-harness/develop/basic/)
- [插件配置](https://deepseek-harness.github.io/deepseek-harness/develop/basic/config)
- [开发一个工具](https://deepseek-harness.github.io/deepseek-harness/develop/basic/tool)
- [添加 workspace 包](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-a-package)
- [工具编写参考](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-a-tool)
- [添加 LLM 适配器](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-an-llm-adapter)
- [新增设置卡片](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/adding-a-settings-card)
- [API Gateway](https://deepseek-harness.github.io/deepseek-harness/reference/api-gateway)
- [新增 Remote API 实操手册](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/adding-a-remote-api.zh.md)
- [扩展插件形态](https://deepseek-harness.github.io/deepseek-harness/reference/cookbook/extension-cookbook)
- [Web 客户端架构](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/web-client)
- [客户端 Slots](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/slots)
- [Conversation 组装](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/conversation)
- [添加 Web 客户端对话节点](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/conversation)
- [子代理子系统](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/subagent)
- [设置子系统](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/settings)
- [会话持久化](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/persistence)
- [会话格式状态](https://github.com/deepseek-harness/deepseek-harness/blob/master/docs/session-format-status.zh.md)
- [V3 到 V4 迁移](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/session/session-format-v3-to-v4/README.zh.md)
- [PTC 运行时](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/ptc-runtime)
- [用户交互](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/user-questions)
- [宿主级 Schedule](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/schedule)
- [OTel 通道](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/telemetry/otel/README.zh.md)
- [升级指南（v0.2.3 / v0.3.0 / v0.4.0 目录）](https://github.com/deepseek-ai/deepseek-harness/tree/master/docs/upgrade-guide)
- [交付物子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/deliverables.zh.md)
- [文件系统](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/filesystem)
- [工作区](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/workspace)
- [用户反馈](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/feedback.zh.md)
- [网络代理指南](https://deepseek-harness.github.io/deepseek-harness/guide/network-proxy)
- [会话引用](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/session-reference)
- [打包与安装插件](https://deepseek-harness.github.io/deepseek-harness/develop/basic/publish)
