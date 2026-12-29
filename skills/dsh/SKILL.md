---
name: dsh
displayName: dsh
slug: dsh
iconUrl: "https://skillhub-1388575217.cos.accelerate.myqcloud.com/skill-comments/uploads/612977/da575d0cd3fd423383975219fcf3695a.jpg"
description: >-
  用户需要安装、运行、配置、排错或扩展 DeepSeek Harness（dsh）时使用，包括 profile 组合、Web 界面、工作区、工作区文件、智能体模式预设、无头任务、SDK、ACP、插件、Cordis、工具、模型适配器、会话、会话格式迁移、会话持久化、网络代理、设置卡片、图片和文件附件、文件交付、反馈、文件引用、Remote API、会话投影、子代理、智能体团队、会话导出和能力接缝。
metadata:
  author: Tnnevol
  version: "1.7.0"
---

# dsh 技能

使用本技能处理 DeepSeek Harness（简称 dsh）的安装、使用、配置和开发问题。它依据 `sources/dsh`（deepseek-harness 文档子模块，锁定 `dsh-v0.4.0-rc.1`）的中文文档快照整理；需要精确的类型、配置字段或当前实现时，优先读取该快照或用户工作区中的源项目文档和源码。

## 何时使用

- 用户提到 dsh、DeepSeek Harness、Cordis、profile、组合包或 Harness 插件。
- 用户需要运行 Web 界面、选择工作区或智能体模式预设、一次性无头任务、源码版本、Python SDK 或 ACP。
- 用户需要添加工具、模型适配器、服务、事件、会话节点、文件系统或其他可替换能力。
- 用户需要解释智能体轮次、工具流水线、会话日志、配置覆盖、插件生命周期、Web 设置卡片、图片附件、文件引用、子代理、智能体团队、会话导出或排错方法。

## 安装

### 使用已发布版本

~~~sh
npx @deepseek-ai/dsh web
~~~

真实模型调用需要 DEEPSEEK_API_KEY。不要把密钥写入提交内容、对话或日志；可使用环境变量或项目根目录中被忽略的 .env 文件。

### 使用源码

源码开发要求 **Node.js `^24.22.3 || >=26.13.1`**（0.2.3-alpha.2 起要求 24.22.3+ 或 26.13.1+，不再支持更早的 24/26），并使用仓库固定的 pnpm 版本。当前源项目版本为 `0.4.0-rc.1`，仍处于开发者预览阶段，未来可能包含破坏性变更：

~~~sh
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
corepack enable
pnpm install
pnpm run typecheck
pnpm run build
pnpm dsh web
~~~

仓库当前固定使用 `pnpm@11.28.5`；启用 Corepack 后不要用其他 pnpm 主版本替换它。

源码运行前，首次检出或构建产物需要更新时先执行 pnpm run build。开发态启动器 pnpm dsh 会直接运行 TypeScript 入口；已发布版本使用构建后的入口。源码运行时从启动环境或 `$DSH_HOME/.env` 读取 `HTTP_PROXY`、`HTTPS_PROXY` 和 `NO_PROXY`，不需要额外的 Node 代理开关；企业 TLS 代理可通过 `NODE_EXTRA_CA_CERTS` 提供证书，详见[网络代理指南](https://deepseek-harness.github.io/deepseek-harness/guide/network-proxy)。

## 使用

先根据任务读取对应参考：

| 任务 | 必读参考 |
| --- | --- |
| 运行 profile、Web、无头任务、插件管理或查看配置 | [命令行与 profile](references/cli.md) |
| 理解 Cordis、事件、会话、工具流水线或能力归属 | [架构与运行时](references/architecture.md) |
| 编写插件、工具、服务、事件、模型适配器或 Web 节点 | [扩展开发](references/extension.md) |
| 配置插件索引源、定时提醒、模型目录，或把 Web UI 发布到反向代理后 | [用户指南](references/user-guide.md) |
| 查找项目文档、子系统和生成目录 | [文档索引](references/docs-map.md) |

常用命令：

~~~sh
dsh web
dsh --profile web --dump-config
dsh --profile headless "总结当前工作区"
dsh --profile sdk
dsh --profile sdk-minimal
dsh --profile acp
dsh web --no-open
dsh plugin --profile <name> add <package-or-git-spec>
dsh -V
~~~

dsh web 是 --profile web 的别名，默认监听 127.0.0.1:3080；`--no-open` 可以关闭本机启动后的默认浏览器交接。无头模式接收一条任务文本，成功完成时退出码为 0，其他结束原因退出码为 1。`sdk` 与 `sdk-minimal` 通过标准输入输出承载 JSON-RPC，`acp` 承载 Agent Client Protocol。启动器参数必须出现在应用参数之前；应用参数从第一个无法识别的令牌开始交给 profile。

首次打开 Web 界面时，先在“设置 → 模型”中保存模型配置，再选择工作区；未选择工作区前不能输入任务。内置智能体模式对应五个随附 preset：`standard`（标准模式，功能完整）、`chat`（聊天模式，纯对话，只带 persona、`tool-web` 与上下文压缩；0.3.0-rc.5 起用 `tool-registry-native` 的 `allow: [web_search, web_fetch]` 把可调用工具限制为网页工具，并省略常规工作目录提示，需其他工具请用 `standard`）、`ptc`（PTC 模式，通过 `run_code` 调用工具并组合多步操作）、`minimal`（极简模式，只提供按平台选择的持久 shell 与 `read_image`）、`cordis`（创造模式，用于编写自定义智能体预设与插件）。`standard` 与 `cordis` 额外提供 `cordis_inspect` 只读运行时检查。基于 base 的默认文件编辑工具是 `read`、`write` 和 `edit`；`str_replace_editor` 需要显式通过 patch 启用。源码中的 `web`、`headless`、`sdk`、`sdk-preset`、`sdk-minimal`、`acp` 和 `cua-mcp` profile 会在首次使用时自动初始化。

## 关键规则

1. **所有能力都是插件。** 模型适配器、工具、会话、提示词、文件访问和 agent loop 都通过 Cordis 挂载；扩展优先新增插件或替换配置层，不要把功能硬编码进启动器或循环。
2. **改动 packages/ 前先读架构文档。** 先确定能力的 Service Definition、Provider 和 Consumer，再选择已有 seam 或事件扩展点。
3. **理解 patch 的整行替换语义。** profile 组合包、profile 自身的 cordis.patch.yml、$DSH_HOME/cordis.patch.yml 和命令行 --patch 按顺序叠加；后者覆盖前者。同一条配置行被 patch 时，config 是整体替换而不是深度合并，覆盖时必须保留需要的 !!js 表达式。随附的内置组合包（`@deepseek-ai/dsh-official-bundles`）始终从当前运行的 dsh 安装目录解析；0.2.3-alpha.3 起安装进 profile 的包不再替换 bundle 以同名插入的插件行所加载的包。
4. **模型可见内容必须可回放。** 进入模型请求的新增上下文要扩展 SessionEventMap 并从会话日志派生；不要只写实时 agent/* 状态。
5. **图片附件必须先校验并持久化。** 使用 `ctx.attachments` 的 `validateImage`、`admitEncodedImages`、`saveImage`、`saveImages`、`readImage`、`readImageRequest` 和 `imageHostPath`；批量保存要先完成全部校验。只有协议边界的 `EncodedImageAttachment` 可以承载 Base64，事件和模型仍只传递不透明附件引用；`imageHostPath` 返回宿主路径后，还必须由当前执行文件系统判断模型工具是否可读。
6. **文件引用只提供路径，不提供文件内容。** `@file` 补全由 `ctx.fileReferences` 和匹配实际 `read` 工具命名空间的提供方负责；选中后写入 `@path` 或 `@"path with spaces"`，模型必须再调用文件工具读取内容。
7. **客户端能力通过 Remote 生成契约暴露。** 宿主端控制器使用 `@Remote` 声明方法，构建时生成客户端投影；客户端通过 `ctx.remote` 调用，Connection 负责连接代际、认证和相关性，Gateway 负责分发与逻辑流。Remote 调用返回 `RemoteResult<T>`，失败统一使用 `RemoteError` 和 `<domain>/<reason>` 错误码；客户端按 `result.ok` 与 `error.code` 分支，不要使用 `instanceof` 判断。固定宿主信息从 `ctx.remote.$host` 读取，不要绕过这些边界直接让浏览器访问宿主服务。
8. **智能体团队是根 Session 可选的任务板，成员能力归 subagent 控制。** Team 随 base 组合提供，按根 Session 选择（`agentTeam.enabled`，后代共享；0.4.0 起模型菜单的团队开关同时写入新根 Session 的默认值 `agent-team.defaultEnabled`，默认仍为关闭）。只有四个任务板工具属于 Team（`team_task_create` / `team_task_get` / `team_task_list` / `team_task_update`）；`list_agents`、`send_message`、`wait_agent`、`interrupt_agent` 是标准 subagent 控制工具，不受 Team 模式影响。**注意 `interrupt_agent` 默认关闭**：base 组合与 Web 的 standard/cordis/ptc preset 都设了 `tool-subagent-control` 的 `config.interrupt: false`；需要中断能力时在 profile 的 `cordis.patch.yml` 把该行改为 `interrupt: true`（Web/desktop 要 patch 对应 `preset-<name>` 声明的完整 config），重启并新建 Session 才生效。任务更新使用 `revision` 做比较并交换，`writeScopes` 只是提示而不是锁；`blockedBy` 必须无环。旧 roster 与邮箱仅作历史解码保留，不再投递。
9. **持久会话经 SessionHandle 写入。** `ctx.sessionPersistence.create()` 和 `ctx.sessionPersistence.open()` 返回 `SessionHandle`，使用 `read()`、`append()`、`flush()` 和 `close()` 管理日志；`flush()` 是耐久屏障，并发写入遵守单写者约束。0.2.3-alpha.4 起会话数据改为经 `ctx.sessionData`（`@deepseek-ai/dsh-session-data` 库 + `@deepseek-ai/dsh-session-data-persisted` provider）创建、恢复和 fork，`SessionHandle` 仍是底层持久化接缝。
10. **生命周期必须可逆。** 通过 ctx.on()、注册表或 ctx.effect() 建立的资源要能在插件卸载、HMR 和退出时清理；异步清理必须等待完全停稳。
11. **不要凭记忆猜配置和类型。** 优先运行 --help、--dump-config，再查看当前分支的配置目录、子系统页面或源码。
12. **会话投影必须通过既有能力接缝接入。** `ctx.sessionProjections` 负责按提交事件增量折叠领域状态（0.3.0-alpha.1 起每个单元的状态注册在 `ctx.sessionData` 上）；读取客户端视图用 `getProjections(session, keys?)`——`snapshot()` 与 `snapshotData()` 已弃用并转调它。缺少注册表或必需的投影键时要明确失败，不能静默提供默认值。`SessionSeq` 是事件序号，`SessionLogOffset` 是日志读取偏移，二者不能混用。
13. **当前会话格式是 V4（已发布基线）。** `SESSION_FORMAT_VERSION` 和定稿/发布状态记录才是格式权威；`latestFinalizedVersion: 4`、`latestReleasedVersion: 4`（证据标签 `dsh-v0.2.0-rc.2`，0.2.2-rc.4 时代的技能误记为 3）。V3→V4 由 `@deepseek-ai/dsh-session-format-v3-to-v4` 负责，V4 将工具结果提升为 `tool` 角色消息、引入 `developer/message`、生产者来源和 `forked` 轮次结束；物理 generation 发布后不可重命名、替换或删除，未来格式要明确拒绝，不要手工改写会话文件。
14. **模型需要用户接收文件时必须显式交付。** 文件创建或修改完成后，在最终回复前调用 `present`，传入 Session 文件系统可访问的文件路径；仅在回复中提及路径不等价于交付，`present` 不复制文件内容。
15. **工作区文件读取遵守 Session 授权。** `workspaceFiles` 负责有界文本或字节读取、目录列举和变更流；文件读取可按文件系统权限访问工作区外路径，但 `list` 与 `changes` 只允许 Session 工作区，不能自行拼接宿主路径绕过检查。
16. **反馈不启动模型轮次。** `/feedback`、`sessionFeedback` 和消息反馈都写入会话日志，不进入模型历史；消息反馈使用版本令牌做比较并交换，过期更新应报告冲突而不是覆盖。
17. **CLI 的 profile 与诊断行为以当前参考为准。** `dsh <name>` 是 profile 简写，`--dump-config-schema` 输出 JSON Schema，必需插件启动失败会写入 `$DSH_HOME/logs/startup-<timestamp>-<uuid>.log`；不要把 schema dump 当作实际配置值，也不要在分享诊断前忽略其中可能包含的凭据或配置。
18. **Schedule 已随 Web 组合内置，多数可选能力仍需显式启用。** `@deepseek-ai/dsh-web-app` 在每个 Web profile 中挂载 `schedule` 与 `ui-schedule`，`standard`/`cordis`/`ptc` preset 声明时钟读数和四个 `schedule_*` 工具，`minimal` 与 `chat` 不声明。`@deepseek-ai/dsh-web-app` 同样挂载 `tool-session-control`（`session_send_message`，**默认 `disabled: true`**，需在 profile 的 `cordis.patch.yml` 加 `- id: tool-session-control` / `disabled: false` 并重启）。自动电脑操作已从可选 bundle 移入**内置插件配置**，且**自 0.3.0-rc.5 起默认开启**（`ui-cua.enabled` 默认 `true`，按 profile 保存；关闭用插件页开关或在 patch 里设 `enabled: false`）；Chat 预设不提供 `cua`/`cua_run_code`；`blockSystemInput` 默认为空（允许模型请求使用系统鼠标和键盘，每会话首次请求需授权），设 `true` 才禁止；窗口坐标选项 `relative` 已改名为 `normalized`。Office 工具包改名为 `@deepseek-ai/dsh-tool-document`（`document_render` / `document_convert` / `document_recalculate`）。PTC 代码执行、浏览器操作等仍按对应 bundle 或 profile 显式启用。
19. **工作区改动摘要与文件交付属于不同事实。** `@deepseek-ai/dsh-workspace-changes` 通过 `workspace/changes` 记录一轮改动摘要，`@deepseek-ai/dsh-tool-present` 通过 `deliverables/presented` 声明用户要接收的文件；前者默认只供客户端读取，后者只记录路径，不复制内容。
20. **OTel 上报通过共享 `ctx.otel` 服务创建通道。** base 组合挂载 `@deepseek-ai/dsh-otel`；产品埋点（`ctx.productTelemetry`）和 Session 上传（`ctx.sessionTelemetry`）适配器都从它获取独立通道，Session 上传按 `maxRequestBytes`（上限 4,000,000 字节）分包串行发送。桌面产品埋点与 `ctx.productAnalytics` 采集仅在 Desktop profile 启用，普通 Web 客户端不采集产品事件。
21. **提醒工具在 0.2.2 已改名，且语义变更为重复规则。** 四个工具是 `schedule_create`、`schedule_list`、`schedule_view`、`schedule_edit`；旧的 `schedule_update`、`schedule_delete` 已不存在，改名后不要再按旧名字调用。`schedule_edit` 同时负责修改、暂停、恢复和删除。提醒使用 RFC 5545 重复规则（例如每个工作日 09:00 或仅一次），并选择投递目标：当前会话、首次投递时创建的新会话，或每次投递都新建会话。子代理能看到这四个工具，但来自被委派子代理的调用会被工具拒绝。**Schedule 已随 `@deepseek-ai/dsh-web-app` 内置**（`schedule` 与 `ui-schedule` 行），不再是可选 bundle；`@deepseek-ai/dsh-experimental-schedule-bundle` 已移除。
22. **插件索引取代「插件市场」的命名。** 实验性 bundle 与界面文案已从「自定义插件市场」改为「自定义插件索引」，`plugin_market` 工具名保留。JSON 索引文件格式、`http:`/`https:` 约束、来源确认框与生成器用法不变；索引仍是第三方内容，DSH 只校验格式不校验声明。`plugin_market` 工具由 `@deepseek-ai/dsh-plugin-market` 提供。
23. **Forge 与 LiveShare 是可选的能力 seam。** `ctx.forge` 负责注册提供方、URL 映射、`findByHead` 与 readiness，针对单个变更请求的调用分到 `ctx.forge.status` / `actions` / `code` / `review` / `discussion` / `viewer` 六个子服务（0.4.0 起，`inject` 需列出用到的子服务）；`ctx.forgeSession` 把变更请求绑定到 Session，GUI 消费者提供 `ctx.forgePanel`；还提供 `@deepseek-ai/dsh-forge-gitlab`（GitLab 提供方，0.2.3-alpha.1 起）。LiveShare 通过独立服务端把会话分享给外部 viewer，viewer 永远拿不到所有者的工具，其每个请求都由宿主以 `share-viewer` principal 在自己受限的沙箱里代跑。两者默认关闭，只有显式组合 bundle 才加载。

24. **工作区拥有环境而不是路径（0.4.0）。** `workspace` 存储域升到版本 3：工作区记录 `title`/`defaultEnvironmentId`/`sessionIds`，默认环境持有一组有序目录资源（第一个是主目录）；`Workspace.path` 与 `Workspace.status()` 已移除，改读 `ctx.workspaceRegistry.environments.mainDirectory(id)` / `setResources(id, resources)`。多个工作区可共享目录，归属按 id；Schedule 与 Webhook 用 `workspaceId` 指定工作区（`schedule` 存储域 v3），`create.cwd` 只表示不属于任何工作区的会话。
25. **Agent 统一经 `ctx.agents` 创建（0.4.0）。** `ctx.agentLoop.create()` 已移除，改用 `ctx.agents.create({ sessionId?, agentOptions?, meta? })`（可省略 sessionId 启动空白会话）；工厂契约 `AgentFactory.start(ownerCtx, request)` 取代 `createAgent`/`createFromData`/`resume`。`ctx.agents.createFromData(data, options?)` 接收新建、导入或 fork 得到的可写数据，`ctx.agents.resume({ resumeSessionId })` 恢复已存储的 Session；`ctx.agents.register()` 仅测试用 `registerTestAgent(ctx, agent)`。
26. **Cordis 关联服务键改用 `:`（0.4.0）。** `inject`、`ctx.inject()`、`ctx.get()`、`ctx.set()`、`ctx.provide()`、`ctx.isolate()`/`intercept` 中写 `remote:<namespace>`、`connection:authentication`、`uiSession:sessionStatus`（`ctx.remote.<namespace>` 属性访问不变；当前运行时仍兼容旧 `.` 键名但无告警，后续会移除）。`ctx.on()`/`ctx.once()` 的第三个参数改为 `EventOptions` 对象（`{ prepend: true }`），布尔简写不再生效。timer 服务键为 `std:timer`，`ctx.timer` 由 `ctx.std.timer` 取代。
27. **workflow 与 ralph 已移除（0.4.0）。** 不再提供 `workflow` 与 `ralph` 工具、执行引擎及相关包（`dsh-workflow*`、`dsh-tool-ralph`、`dsh-client-ui-workflow-run`、`dsh-experimental-ralph-bundle`）；`docs/subsystems/workflow.zh.md` 已删除，工具目录从 86 个变为 84 个。委派任务改用 subagent，需要编排的插件可用 `delivery: 'caller'` 启动 subagent 激活并读取结果。
28. **PTC Node 运行时收敛为 `scoped-repl`（0.4.0）。** `@deepseek-ai/dsh-ptc-runtime-node` 移除 `executionMode`、`scriptPersistence`、`replScoped` 与 `./configuration`，始终使用严格模式 scoped-repl；状态保留由 `PtcRunRequest.stateOwner` 决定（`run_code` 传 Agent，每个存活所有者常驻一个进程、默认 512 MiB V8 堆上限、无空闲回收；省略则用临时进程）。`CuaAccess.ptcConfiguration()` 只返回 `{ persistent }`。
29. **新增会话搜索子系统（0.4.0）。** base 与 Web 组合自带 `session-search-sqlite`，通过 `ctx.sessionSearch` 提供会话内容搜索（`search()`/`stream()`，索引按存储来源放在 `<DSH_HOME>/cache/session-search/`）。工具 `session_search`/`session_event_search` 用可选 `fields`（`title`/`prompt`/`response`/`thinking`/`tool-call`/`tool-result`）筛选，旧参数 `availability`/`event_types`/`event_surfaces`/`surfaces` 已移除；Remote 的 `session/search` 由流式 `session/searchStream` 取代，`session/page` 由 `session/events` 取代。`session-query-sqlite` 的 `openAt` 不再影响搜索。
30. **事件与其他 API 更新（0.4.0）。** `agent/request-error` 由 waterfall 事件 `agent/request-finish` 取代（`reason: FinishReason` 区分结束类型，`config` 替代 `provider`，返回 `{ kind: 'retry' }` 会重发任何尝试）；`agentCarrier(agent)` 由 `scopeTarget(agent, agent)` 取代；`parentAgentOptionsForDelegation` 移除，改用 `parent.model.current()` 与 `resolveChildAgentOptions(parent, requested, childDepth)`；子代理不再支持 `outputSchema`/`structured_output`，读 `result.output` 前先检查 `stopReason`；`JobRegistry` 新增 `detach(id, caller?)` 与 `'detached'` 事件；`@deepseek-ai/dsh-agent-tool-presentation` 已移除，自定义 preset 直接挂载原生或 PTC 根工具注册表。
31. **压缩与凭据行为更新（0.4.0）。** `@deepseek-ai/dsh-compaction-basic` 拒绝未知键 `compactionRetries`（会让插件加载失败）；默认不再保留原始消息尾部，改为在检查点引用近期对话（`quoteRatio` 0.16 / `quoteTokens` 32768，`retainTail: true` 才保留原始尾部）；压力阈值默认 `thresholdRatio: 0.9`、`headroomTokens: 32768`，不再扣除请求输出上限。`credentials` 条目在 `web`/`acp`/`sdk`/`sdk-preset` 等 profile 启动时成为必需项，激活失败会 `startup failed` 并以退出码 1 结束（`headless` 禁用它、`sdk-minimal`/`cua-mcp` 不含它）。
32. **辅助模型与模型配置（0.4.0）。** 设置 → 模型 → 辅助模型配置共用的 `auxiliary-model` 行（`model` 默认 `automatic`：优先账号 DeepSeek Flash，其次 API key Flash，最后主模型）；任务行 `auxiliary-model-session-title`/`-timeline-report`/`-translation`/`-auto-review` 用 `model`（`auxiliary`/`primary` 或固定 provider+model）与 `reasoningEffort` 单独设置，自动审查默认主模型。翻译的付费提供方名 `deepseek-account`/`deepseek-official` 改为 `llm`；DeepSeek 模型默认勾选文本和图片；推理等级的 `off` 行 API 参数值可为空；pi-ai 请求图片尺寸缺省上限 2000 像素（`requestImageMaxDimension` 可覆盖）。标题/时间线/自动审查请求可能向 DeepSeek 上传待上传的会话事件，受 `session-log-deepseek` 的 `enabled` 配置约束。

## 扩展开发工作流

1. 明确需求是运行配置、用户级插件，还是仓库内新包。
2. 用架构与运行时把需求映射到服务、事件、工具、会话、会话格式、设置卡片、图片或文件附件、文件交付、工作区文件、文件引用、Remote、子代理、智能体团队或 UI seam。
3. 阅读对应的中文教程或实操手册；复杂能力不要直接改 agent loop。
4. 为注册、卸载、错误路径和真实组合入口补充测试；模型可见或用户可见变化需要快照或端到端覆盖。
5. 运行与改动表面匹配的最小检查集；包或构建产物变化时再增加 pnpm run build、pnpm run typecheck、pnpm run lint 等检查。
6. 文档变更运行 pnpm run doc-sync，并保持中英文配对和生成目录同步。

## 功能概览

- **运行时组合**：用具名 profile、组合包和 patch 叠加出 Web、无头、SDK 或 ACP 运行时。
- **智能体模式**：使用 `standard`、`chat`、`ptc`、`minimal`、`cordis` 五个随附 preset（`chat` 自 0.3.0-alpha.1 起提供：persona + `latest-reminder` + `tool-web` + 上下文压缩，适合纯对话；0.3.0-rc.5 起只允许 `web_search`/`web_fetch`，其他工具调用返回 `UNKNOWN_TOOL`，并省略常规工作目录提示）。按需选择工具集合和扩展能力（`workflow` 与 `ralph` 工具已在 0.4.0 移除）。
- **模型接入**：通过 ctx.llm 注册适配器，统一处理流式分片、工具调用、用量、取消和错误；模型目录发现支持 `openai-completions`、`openai-responses`、`anthropic-messages` 和 `google-generative-ai`（Gemini API，基础 URL 含 API 版本，如 `https://gateway.example/v1beta`）。模型配置在 `$DSH_HOME/profiles/<profile>/cordis.patch.yml`（旧文档里的 `settings.yaml` 已弃用）；部署方可在 `$DSH_HOME/cordis.patch.yml` 为全机 profile 提供 provider。
- **模型工具**：通过 ctx.tools.register() 注册 schema、执行器、策略钩子和 UI 展示投影。
- **会话与 agent**：通过 `SessionHandle` 和 JSONL 持久化提供方记录模型可见事实，通过实时 agent 事件协调输入、步骤、请求、继续执行和错误恢复。
- **会话格式**：使用 V4 当前逻辑格式和 v0→v1→v2→v3→v4 相邻迁移链，保留旧 generation 并在不支持时报告格式错误。
- **网络代理**：从启动环境或 `$DSH_HOME/.env` 读取 `HTTP_PROXY`、`HTTPS_PROXY`、`NO_PROXY`；支持企业 CA 配置，不支持 SOCKS 代理地址。
- **工作区文件与交付**：通过 `workspaceFiles` 提供有界文件预览和变更观察，通过 `present` 声明用户要接收的文件，并支持默认应用打开。
- **Web 扩展**：通过设置卡片暴露配置和凭据，通过可回放的图片附件引用传递富内容，通过 Remote 和客户端适配器接入浏览器；会话投影为客户端提供按会话派生的完整状态。
- **文件与会话**：提供 `@file` 路径补全；通过 `/export` 将会话树、子会话和附件作为 ZIP 下载，导出不会创建模型轮次。
- **子代理与任务**：通过子代理能力接缝启动一次性或可继续的后台工作，并检查能力、权限、可选 provider/model/reasoningEffort 和任务生命周期。`list_agents` 返回 `{ running, limit, agents }`（0.2.2-rc.5 起）。
- **智能体团队**：通过 `ctx.agentTeams` 管理整棵子代理树共享的任务板；按根 Session 开关，成员协作使用标准 subagent 控制工具。
- **用户反馈**：通过 `/feedback`、`sessionFeedback` 和 `messageFeedback` 记录 Session 或单条 assistant 消息的反馈，不触发模型工作。
- **PTC 与动态工具**：通过 `ctx.ptcRuntime` 运行绑定安全的 TypeScript/Python 程序；支持运行期间的工具更新时，按路由能力将工具增删以持久 `tool` 事件记录并回放。0.4.0 起 Node PTC 始终使用严格模式 scoped REPL（顶层 `return` 被拒绝；`executionMode`/`scriptPersistence`/`replScoped` 已移除），状态保留取决于是否传入 `stateOwner`（`run_code` 传 Agent，每个存活所有者常驻进程）。工具执行器为根注册表（`ctx.tools.setRoot()`，移除 `setExecutor`）。
- **可选集成**：提供用户问题、MCP 资源、语音输入、朗读（read-aloud）、账号模型路由、执行宿主（`exec-host`）、IM 自动化等可选能力，是否启用以当前 profile 组合为准；定时提醒已随 Web 组合内置；会话内容搜索由内置的 `session-search-sqlite` 提供（`ctx.sessionSearch`）。
- **Forge 与 LiveShare（实验性）**：`@deepseek-ai/dsh-experimental-forge` 提供读取 PR/MR 变更请求的 `ctx.forge` 能力（0.4.0 起变更请求操作分到 `status`/`actions`/`code`/`review`/`discussion`/`viewer` 六个子服务），forge-github 是 GitHub 提供方，forge-session 把变更请求绑定到 Session；LiveShare bundle 通过独立服务端把会话分享给外部 viewer，viewer 在宿主的受限沙箱里代跑，拿不到所有者的工具。两者默认关闭，随包可选。
- **Windows ACL 沙箱**：Windows 上 `@deepseek-ai/dsh-sandbox-windows-acl` 用受限令牌把子进程写入与删除限制在工作区和私有临时目录。
- **隐私与遥测**：默认按反馈门控；`DSH_TELEMETRY_MODE=DISABLED` 可强制全部留在本地，详细规则见命令行参考。
- **能力替换**：文件系统、shell、终端、沙箱、审批、子 agent、Web、存储和持久化均通过可替换 seam 接入。
- **开发方式**：既可以用本地 cordis.yml 或 --patch 快速验证，也可以发布带 dsh.bundle 声明的插件包供 profile 安装。

## 排错与验证

- 启动失败先看 Node 版本：0.2.3-alpha.2 起要求 **Node.js `^24.22.3 || >=26.13.1`**（内置 undici 含 2026 年 11 月安全修复的版本），用旧版本启动会直接失败，需升级 npm 安装环境、源码检出、容器和 CI 中固定的 Node 版本（桌面应用与 Python SDK 内置运行时不受影响）。
- 启动失败：先用 dsh --profile <name> --dump-config 检查组合后的配置、patch 顺序和未匹配目标。
- 参数不生效：确认启动器参数位于应用参数边界之前，并检查 patch 是否整体替换掉了读取 ctx.cmdlineArgs 的 !!js 配置。
- Web 首次使用异常：确认已在设置中保存模型并选择工作区，再检查工作区中的 AGENTS.md、权限模式和工具模式。
- 工具模式启动失败：确认 `DSH_TOOLS_MODE` 只使用 `native`、`ptc` 或 `both`，不要使用旧的 `code` 值。
- 文件编辑工具缺失：确认当前 profile 默认使用 `read`、`write`、`edit`；需要 `str_replace_editor` 时在 profile、home 或本次调用的 patch 中显式插入对应配置。
- 会话格式无法读取：确认当前写入器为 V4，检查持久化 provider 是否包含 V3→V4 迁移；不要删除旧 generation 或把未来格式强行降级。
- 文件没有出现在交付卡片：确认文件已经创建且可由当前 Session 文件系统访问，并在最终回复前调用 `present`；仅输出文件路径不会生成交付声明。
- 工作区文件预览失败：确认请求携带正确的 Session 身份和工作区作用域；文本读取使用行窗口，字节读取使用 `readBytes`，目录与变更观察不能越过工作区。
- 反馈操作失败：消息反馈使用当前 `version` 做 `ifVersion` 比较并交换；Session 级反馈只接受 live Session，反馈事件不会进入模型上下文。
- 提醒工具不可用或报「未知工具」：Web 组合现已内置 `schedule` 与 `ui-schedule`，检查当前 preset 是否属于 `standard`/`cordis`/`ptc`（`minimal` 与 `chat` 不声明这四个工具）；确认调用的是 `schedule_create` / `schedule_list` / `schedule_view` / `schedule_edit`，`schedule_update` 与 `schedule_delete` 在 0.2.2 已改名。旧的 `@deepseek-ai/dsh-experimental-schedule-bundle` 已移除，加载时会从 `dsh.profile.bundles` 自动清理。
- PTC 或代码工具不可用：检查当前 preset 是否启用了 `ptc`/代码工作工具，以及是否挂载了匹配的 `dsh-ptc-runtime` 后端。
- 启动失败但终端信息不足：读取 `$DSH_HOME/logs/startup-<timestamp>-<uuid>.log`，分享前先检查日志中的配置、路径和凭据内容。
- 网络代理不生效：确认 `HTTP_PROXY`、`HTTPS_PROXY` 在启动前已设置，或写入 `$DSH_HOME/.env`；用 `NO_PROXY` 排除目标，用 `NODE_EXTRA_CA_CERTS` 处理 TLS 拦截代理，并注意 SOCKS 地址不受支持。
- 会话没有落盘：改用 `ctx.sessionData.create()`（或 `open()`/`fork()`）创建会话数据，再经 `ctx.agents.createFromData(data, options)` 发布 Agent；`ctx.sessions.create` 与旧静态工厂在 0.2.3-alpha.3 已移除。恢复已存储的 Session 用 `ctx.agents.resume({ resumeSessionId })`；`ctx.agentLoop.create()` 在 0.4.0 已移除。需要即时持久性屏障时调用 `ctx.sessions.flush(session)`。
- 模型列表为空：检查适配器协议、`baseURL`、凭据和发现接口；`anthropic-messages` 使用 `/v1/models?limit=1000`，不会继续读取 `has_more`。
- Remote 调用失败：按 `RemoteResult<T>` 的 `ok` 字段分支，并按 `error.code` 处理；取消一元调用时应检查 `gateway/cancelled`，不要依赖异常捕获或 `instanceof`。
- 会话投影缺失：确认消费方注入了 `sessionProjections`，并检查所需投影键是否已由领域插件注册；不要用默认状态掩盖能力缺失。
- 插件不加载：检查模块路径、inject 服务是否存在、配置 schema 是否通过，以及是否误把 profile 参数交给了启动器。
- 运行时行为异常：先查看 session/event 持久日志，再区分实时 agent/* 事件、工具 tools/* 事件和模型 llm/stream 事件；需要搜索或遥测时核对 `DEEPSEEK_SEARCH_BASE_URL`、`DSH_TELEMETRY_MODE`、`DSH_TELEMETRY_OTLP_URL` 和 `DSH_TELEMETRY_DISABLED`；Session Log 随官方 API 请求的上传可在 Web「设置 → 通用」开关或 `session-log-deepseek` 的 `enabled` 配置关闭。
- 源码运行旧版本：重新执行 `pnpm run build`；`pnpm dsh` 不会判断构建产物是否新鲜，旧的前端产物可能继续被使用。
- 图片显示或恢复异常：确认附件已经通过 `ctx.attachments` 校验并持久化，且会话事件保存的是不透明引用；模型工具使用 `imageHostPath` 时还要检查当前执行文件系统的可读性。
- 文件补全异常：确认文件引用提供方与 `read` 工具使用同一命名空间；`@file` 只插入路径，不会把文件内容直接放进提示词。
- 团队或导出异常：Agent Teams 的任务板由整棵子代理树共享（`agentTeam.enabled` 按根 Session 开关），成员消息走标准 subagent 控制工具（`list_agents` 返回 `{ running, limit, agents }`）；会话导出使用逐会话原始产物后端，`/export` 由浏览器下载而不是写入宿主路径。
- 源码提交前：按改动范围运行相关单元测试、真实组合测试或快照；需要发布入口时使用构建产物验证，不要只验证 tsx 源码入口。

- 工具只读不生效 / 找不到工具：0.2.3-alpha.3 起工具执行器改为根注册表（`ctx.tools.setRoot(registry)`），`setExecutor()` 与 `ToolExecutor` 已移除；`ctx.tools.get()`/`getAll()` 返回选中的根注册表条目，PTC 根注册表下只有 `run_code`；`register(tool, { when })` 改为 `AgentToolRegistry` 的 `set(agent, names)`。
- 文档/Office 工具找不到：工具包与工具名已改名 `@deepseek-ai/dsh-tool-office` → `@deepseek-ai/dsh-tool-document`，`office_render`/`office_convert`/`office_recalculate` → `document_render`/`document_convert`/`document_recalculate`；`ctx.officeKit` 服务名不变。内置 `office-docx`/`office-pptx`/`office-xlsx` 技能已合并为单个 `office` 技能。
- 插件客户端报 React 错误：0.2.3-alpha.3 起 Web 与 Desktop 客户端运行 React 19（`react`/`react-dom` 需 `^19.3.1`），自带 React 18 副本的元素无法渲染；`ReactDOM.render`、字符串 ref、函数组件 `defaultProps` 等已移除。
- 会话数据 API 报 `SESSION_DATA_SERVICE_UNAVAILABLE`：0.3.0-alpha.1 起 `ArraySessionData`/`ReadonlyArraySessionData` 需传入所属 `sessionData` 服务作为第二个参数；服务实例过期后 `create`/`open`/`fork` 会被拒绝，应通过当前服务重新打开会话。
- 跨会话发消息不可用：`session_send_message` 在 Web 组合中默认 `disabled: true`，在 profile 的 `cordis.patch.yml` 加 `- id: tool-session-control` / `disabled: false` 并重启；只对普通 Session 有效（已归档拒绝、subagent 目标不可用），headless/sdk/acp 没有该行。
- 自动电脑操作：0.3.0-rc.2 起从可选 bundle 移入内置插件配置（Web/Desktop 的插件页「内置插件配置」开关，`ui-cua.enabled` 按 profile 保存）；**0.3.0-rc.5 起默认开启**（`enabled` 默认 `true`，未显式设置时启动即加载原生提供方、窗口预览与 `cua`/`cua_run_code` 工具），要关闭在 profile patch 设 `- id: ui-cua` / `config: { enabled: false }` 或用插件页开关。`@deepseek-ai/dsh-cua-bundle` 已移除，`cua-mcp` profile 仍独立加载平台驱动。**0.4.0 起「允许请求使用系统鼠标和键盘」默认开启**（`blockSystemInput` 省略即允许请求，每会话首次需用户授权；设 `true` 可禁止；`cua-mcp` 的 `DSH_CUA_CONSENT=allow` 同时自动批准应用与系统输入两类请求）。窗口坐标选项 `relative` 改名为 `normalized`（0..999 千分比）。原生提供方默认注册 `computer-use` skill（`offerSkill` 默认为 `true`，可设 `false` 关闭）。从源码运行需先构建辅助程序（`pnpm run build:native-cua`；安装版随包分发）。聊天模式不提供 `cua`/`cua_run_code`。
- 找不到 `workflow` / `ralph` 工具或报告未知子系统：0.4.0 已移除这两个工具、执行引擎与 `docs/subsystems/workflow.zh.md`；改用 subagent 委派任务，并清理自定义 preset/patch 中的 workflow/ralph 行与 `config.toolOrder` 条目。
- 工作区相关代码报 `Workspace.path` / `Workspace.status()` 不存在：0.4.0 起工作区拥有环境（`defaultEnvironmentId` + `environments` 目录资源）；读取主目录用 `ctx.workspaceRegistry.environments.mainDirectory(id)`；定时任务与 Webhook 用 `workspaceId` 指定工作区，`schedule.json` 与 `workspace.json` 已升到版本 3，回退前需备份。
- 插件不加载或 `inject` 找不到服务：0.4.0 起关联服务键用 `:`（`remote:<namespace>`、`connection:authentication`、`uiSession:sessionStatus`）；timer 服务键为 `std:timer`（`ctx.std.timer`）；`ctx.on(..., true)` 布尔简写改为 `{ prepend: true }`。
- 工具注册表或 preset 报 `@deepseek-ai/dsh-agent-tool-presentation` 相关错误：该选择器包已移除，预设直接挂载 `@deepseek-ai/dsh-tool-registry-native` 或 `-ptc`；`ctx.agents.register()` 仅保留测试辅助 `registerTestAgent`。
- PTC 配置报错或行为变化：0.4.0 起 `executionMode`/`scriptPersistence`/`replScoped` 已移除，始终 scoped-repl；跨调用保留状态取决于调用是否传 `stateOwner`（`run_code` 传 Agent，常驻进程默认 512 MiB V8 堆上限）。
- 压缩插件加载失败或行为变化：0.4.0 起 `compactionRetries` 是未知键，会让 `@deepseek-ai/dsh-compaction-basic` 加载失败；默认改为引用近期对话（`quoteRatio`/`quoteTokens`），`retainTail: true` 才保留原始尾部；阈值默认 0.9/32768。
- 启动报 `credentials (required)`：0.4.0 起 `web`/`acp`/`sdk`/`sdk-preset` 的 `credentials` 条目激活失败会直接退出（退出码 1）；修复 `$DSH_HOME/.credentials.yaml` 或权限，或在 patch 里 `- id: credentials` / `disabled: true`。
- 旧会话 fork/搜索端点报错：`session.fork` 不再接受 `origin`（侧边对话用 `sidechat.fork`），且只在已存储事件处截断；`session/page` 改用 `session/events`，`session/search` 改用流式 `session/searchStream`；自定义持久化后端需实现 `capabilities()` 与 `reserveDeletion()`。
- 自定义子代理或适配器行为变化：子代理不再支持 `outputSchema`/`structured_output`，读 `result.output` 前检查 `stopReason`；`parentAgentOptionsForDelegation` 与 `agentCarrier` 已移除；监听 `agent/request-error` 的插件改监听 `agent/request-finish`；LLM 映射表声明合并到 `@deepseek-ai/dsh-llm/types`。
- 模型配置或辅助请求异常：0.4.0 起标题/时间线/翻译默认使用辅助模型（`auxiliary-model` 行与 `auxiliary-model-<任务>` 偏好行，可在设置 → 模型 → 辅助模型调整）；翻译提供方改名为 `llm`（`bing`/`google` 不变）；自动审查默认主模型。
- 工作区文件或执行宿主 API 报错：`workspaceFiles` 的六个 RPC 改收 `(sessionId, { path, hostId? }, ...)` 并要求绝对路径，`WorkspaceFileScope.roots` 取代 `workspaceRoot`；`tool-exec-host` 改名 `exec-host-policy`，`ctx.toolExecHosts` → `ctx.execHostPolicy`，`allowHostSwitch` 移除，Session 只能使用加入其 `allowedHosts` 的主机；SSH 执行主机连接默认 10 秒超时（`connectTimeoutMs`）。
- 模型列表缺模型或能力变化：pi-ai 1.10/1.11 目录移除若干聊天模型并降低部分模型容量/推理档位（详见 `docs/upgrade-guide/v0.3.0-rc.2/pi-ai-1-10-model-catalog/` 与 `v0.4.0-alpha.1/pi-ai-1-11-model-catalog/`），失效的 `modelOverrides` 会报目录条目缺失；请求图片缺省上限 2000 像素。
- 模型目录找不到模型却能看到新模型：DeepSeek 路由默认跟随官方发布列表，设置卡片只显示内置模型，新模型只在模型选择器出现；编辑「模型」一节即改用自定义列表，点「恢复默认」重新跟随。
- Node 24.22.3 / 26.13.1 以下启动失败：升级 Node 到 `^24.22.3 || >=26.13.1`，见 `docs/upgrade-guide/v0.2.3-alpha.1/node-24-22-3/`。

## 参考

- [DeepSeek Harness 在线文档](https://deepseek-harness.github.io/deepseek-harness/guide/quickstart)
- [命令行与 profile](references/cli.md)
- [架构与运行时](references/architecture.md)
- [扩展开发](references/extension.md)
- [文档索引](references/docs-map.md)
- [网络代理指南](https://deepseek-harness.github.io/deepseek-harness/guide/network-proxy)
- [模型配置指南](https://deepseek-harness.github.io/deepseek-harness/guide/providers)
- [Python SDK](https://deepseek-harness.github.io/deepseek-harness/guide/python-sdk)
- [官方 CLI 参考](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/reference/README.zh.md)
- [会话格式状态](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/session-format-status.zh.md)
- [工作区文件 API](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/api/workspace-files/README.zh.md)
- [文件交付工具](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/deliverables/tool-present/README.zh.md)
- [V3 到 V4 会话迁移](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/session/session-format-v3-to-v4/README.zh.md)
- [PTC 运行时](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/ptc-runtime)
- [交付物子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/deliverables.zh.md)
- [GitHub 评审会话](https://deepseek-harness.github.io/deepseek-harness/guide/github-review)
- [会话内提醒](https://deepseek-harness.github.io/deepseek-harness/guide/schedule)
- [记忆 MCP](https://deepseek-harness.github.io/deepseek-harness/guide/mcp-memory)
- [升级指南（0.1.7-rc.2）](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/upgrade-guide/v0.1.7-rc.2/schedule-optional-bundle/guide.zh.md)
- [升级指南（0.2.2-alpha.2 合集）](https://github.com/deepseek-ai/deepseek-harness/tree/master/docs/upgrade-guide/v0.2.2-alpha.2)

## 文档源与同步

本技能的参考文件提炼自仓库内子模块 `sources/dsh`（deepseek-ai/deepseek-harness，sparse 检出 `docs/`，固定在 `dsh-v0.4.0-rc.1`，详见 [GENERATION.md](GENERATION.md)）。约定：

- **仅维护简体中文**：改写只依据上游 `*.zh.md` 中文页；英文页与 `.i18n.yaml` 配对文件不纳入本技能。
- **快照即依据**：回答基于锁定快照；用户本地 dsh 版本更高时，以 `--dump-config`、`--help` 和实际源码为准，并注明版本差异。
- **同步流程**：`pnpm start check dsh` 查看状态，`pnpm start sync dsh <tag|latest>` 移动锁定，按 `GENERATION.md` 的步骤改写参考文件并更新版本记录。
