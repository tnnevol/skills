# Generation Info

skills/dsh 的参考文件依据 `sources/dsh`（deepseek-ai/deepseek-harness 子模块，
sparse 检出 `docs/`）的快照手工提炼维护，不复制原文。

- **Source:** `sources/dsh`
- **Pinned tag:** `dsh-v0.4.0-rc.1`
- **Git SHA:** `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`
- **Synced:** 2026-12-29
- **Skill version:** `1.7.0`
- **语言范围:** 仅简体中文（`*.zh.md`）。上游英文页与 `.i18n.yaml` 配对文件不纳入本技能。

## v0.4.0-rc.1 同步记录（2026-12-29）

从 `dsh-v0.3.0-rc.5` 同步到 `dsh-v0.4.0-rc.1`（本地 fork 于 2026-12-26 23:42 提交；shallow clone 的提交计数不可靠，以下按 tag 间树差异统计）。`docs/` 下 119 个中文页变更（59 新增、58 修改、2 删除，+4648/−1377 左右），新增 53 个升级指南、1 个新子系统页（`session-search`）与 5 个 `persistence-changes`；删除 `docs/subsystems/workflow.zh.md` 与 1 个旧升级指南。工具目录从 86 个变为 84 个（移除 `workflow`、`ralph`）。

### 已纳入技能

| 变更 | 说明 | 落点 |
| --- | --- | --- |
| **workflow 与 ralph 移除** | 不再提供 `workflow`/`ralph` 工具、执行引擎及 `dsh-workflow*`/`dsh-tool-ralph`/`dsh-client-ui-workflow-run`/`dsh-experimental-ralph-bundle`；`docs/subsystems/workflow.zh.md` 删除；委派任务改用 subagent | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/docs-map.md` |
| **工作区环境模型（v3）** | `Workspace.path`/`Workspace.status()` 移除，工作区拥有 `defaultEnvironmentId` 与有序目录资源（`environments.mainDirectory(id)`/`setResources`）；多个工作区可共享目录；`environment/change` 会话事件；`workspace/follow`/`WorkspaceView` 携带环境；界面改为编辑工作区对话框（`workspace.edit`、`editProject`）；`workspace/session-stop` 改收 `{ sessionIds }` | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/user-guide.md`、`references/docs-map.md` |
| **Schedule/Webhook 用 `workspaceId`** | `schedule` 存储域升到 v3；`create.workspaceId` 指定工作区，`cwd` 只用于未分组会话，两者互斥；工作区删除后任务投递以 `workspace/not-found` 失败；Webhook 用 `workspaceId` 或 `workspacePath` 二选一；`workspace.rename` 不再有 `workspace/name-conflict` | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/extension.md`、`references/user-guide.md`、`references/docs-map.md` |
| **Agent 创建统一经 `ctx.agents`** | `ctx.agentLoop.create()` 移除；`ctx.agents.create()` 可省 `sessionId`，`createFromData(data)` 接管新建/导入/fork 数据，`resume({ resumeSessionId })` 恢复已存储 Session；`AgentFactory.start` 取代 `createAgent`/`createFromData`/`resume`；`ctx.agents.register` 移除（测试用 `registerTestAgent`） | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/docs-map.md` |
| **Cordis 关联服务键与事件选项** | `inject`/`ctx.inject`/`get`/`set`/`provide`/`isolate`/`intercept` 中关联服务键用 `:`（`remote:<namespace>`、`connection:authentication`、`uiSession:sessionStatus`），属性访问不变；`ctx.on()/once()` 第三参数改 `EventOptions` 对象（`{ prepend: true }`）；timer 服务键改 `std:timer`，`ctx.std.timer` 取代 `ctx.timer` | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/docs-map.md` |
| **PTC Node 运行时收敛 scoped-repl** | `dsh-ptc-runtime-node` 移除 `executionMode`/`scriptPersistence`/`replScoped` 与 `./configuration`；始终严格 scoped-repl，顶层 `return` 拒绝；状态保留取决于 `PtcRunRequest.stateOwner`（`run_code` 传 Agent，每个存活所有者常驻进程、默认 512 MiB V8 堆上限、无空闲回收；省略则临时进程）；`CuaAccess.ptcConfiguration()` 只返回 `{ persistent }` | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/extension.md` |
| **CUA 默认允许请求系统输入** | `blockSystemInput` 省略即允许模型请求使用系统鼠标和键盘（每会话首次需授权，`requireSystemInputApproval: false` 跳过；设 `true` 禁止）；`cua-mcp` 的 `DSH_CUA_CONSENT=allow` 同时批准两类请求；窗口坐标选项 `relative` → `normalized`；辅助程序改为预构建（源码 `pnpm run build:native-cua`，签名用 `DSH_CUA_SIGNING_IDENTITY`/`DSH_CUA_SIGNING_KEYCHAIN`） | `SKILL.md`、`references/cli.md`、`references/user-guide.md`、`references/docs-map.md`、`references/architecture.md` |
| **新增会话搜索子系统** | `ctx.sessionSearch`（`search()`/`stream()`）与 `session-search-sqlite` 随 base 与 Web 提供；六个语义字段与 UTF-16 高亮；工具 `session_search`/`session_event_search` 用可选 `fields`（旧参数移除）；Remote `session/search` → 流式 `session/searchStream`；`session-query-sqlite.openAt` 不再影响搜索 | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/docs-map.md`、`references/extension.md` |
| **Forge 子服务与工作树拆分** | 单个变更请求的调用分到 `ctx.forge.status`/`actions`/`code`/`review`/`discussion`/`viewer` 六个子服务，`findByHead` 失败返回 `ForgeFailure`；工作树选项从 forge 面板移到 `ctx.worktrees`/`ctx.worktreeUi` 与 `@deepseek-ai/dsh-client-ui-worktree`（`plugin:worktree/request`、`sessionWorktree`、`worktree.namePrefix`、`worktree-ui.*` slot） | `SKILL.md`、`references/architecture.md`、`references/docs-map.md` |
| **子代理输出移除与 fork 继承** | 移除 `outputSchema`/`SubagentResult.structured`/`STRUCTURED_OUTPUT_TOOL`，子代理直接返回最终输出（检查 `stopReason`）；移除 `parentAgentOptionsForDelegation`（改用 `parent.model.current()`、`resolveChildAgentOptions`）；进程内 fork 继承父级已记录事件（执行中步骤除外），继承到 `turn/start` 后预设锁定，独立预设用 `provider: 'spawn'` | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/docs-map.md` |
| **压缩行为变化** | `dsh-compaction-basic` 拒绝 `compactionRetries`（未知键导致加载失败）；默认在检查点引用近期对话（`quoteRatio` 0.16、`quoteTokens` 32768），`retainTail: true` 才保留原始尾部；阈值默认 `thresholdRatio: 0.9`、`headroomTokens: 32768`，不再扣除输出上限；`maxTokens` 跟随 `headroomTokens`，否则默认 65536 | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/docs-map.md` |
| **`credentials` 启动必需** | `web`/`acp`/`sdk`/`sdk-preset` 等 profile 中 `credentials` 激活失败会 `startup failed` 退出 1；修复 `.credentials.yaml` 或权限，或在 patch 禁用该条目（`headless` 已禁用，`sdk-minimal`/`cua-mcp` 不含） | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/extension.md`、`references/docs-map.md` |
| **辅助模型** | `ctx.auxiliaryModel` + `auxiliary-model` 共用行（`model` 默认 `automatic`：账号 Flash → API key Flash → 主模型）与 `auxiliary-model-session-title`/`-timeline-report`/`-translation`/`-auto-review` 偏好行；翻译提供方由 `deepseek-account`/`deepseek-official` 改为 `llm`；自动审查默认主模型；辅助请求可能上传会话事件（受 `session-log-deepseek.enabled` 约束） | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/extension.md`、`references/user-guide.md`、`references/docs-map.md` |
| **执行宿主策略改名与允许主机** | `tool-exec-host` → `exec-host-policy`；`ctx.toolExecHosts` → `ctx.execHostPolicy`，投影 `execHostPolicy`，错误类 `ExecHostSelectionError`；每个 Session 有 `allowedHosts`/`setAllowedHosts`，`currentHost`/`setCurrentHost`，`allowHostSwitch` 移除；只有列表多于一台时提供 `list_host`/`change_host`；SSH 连接默认 10 秒超时（`connectTimeoutMs`）；执行主机 bundle 改用工作区添加主机文件夹 | `SKILL.md`、`references/architecture.md`、`references/docs-map.md` |
| **事件、作用域、后台任务与其他 API** | `agent/request-error` → waterfall `agent/request-finish`（`reason`/`config`，`retry` 可带 `beforeResend`）；`agentCarrier(agent)` → `scopeTarget(agent, agent)`；`JobRegistry.detach()` 与 `'detached'` 事件；`@deepseek-ai/dsh-agent-tool-presentation` 移除（直接挂原生/PTC 根注册表）；`workspaceFiles` RPC 改收 `WorkspaceLocation { path, hostId? }` 并要求绝对路径，`WorkspaceFileScope.roots` 取代 `workspaceRoot`；`FileAddress` 支持 `hostId`；`/client/directories` 入口移除（用 `session.workingDirectory()` 等）；LLM 映射表合并到 `@deepseek-ai/dsh-llm/types` | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/docs-map.md` |
| **客户端与 UI 变化** | `ui-commands` 前需加载 `client-commands`；`input-trigger` 服务独立挂载；`ui-sidebar-documentpreview.newFilePreview` 失效（固定只读 CodeMirror，移除设置开关）；`conversation.view` 滚动标记写到滚动区域；Chat 正文重置 `--dsh-chat-content-width`/`--dsh-composer-card-max-width`；工作区对话框/动作改名 | `references/extension.md`、`references/user-guide.md` |
| **模型目录与图片尺寸** | pi-ai 1.10/1.11 移除部分聊天模型、降低部分模型容量与推理档位（见升级指南）；请求图片缺省宽高上限 2000 像素（`requestImageMaxDimension` 可覆盖）；DeepSeek 编辑器新增模型默认同时勾选文本和图片；推理等级 `off` 行 API 参数值可留空 | `SKILL.md`、`references/cli.md`、`references/extension.md`、`references/user-guide.md`、`references/docs-map.md` |
| **Team 默认值** | 模型菜单的团队开关同时写入新根 Session 的默认值 `agent-team.defaultEnabled`；`TeamService.Config(raw).defaultEnabled` 是实时引用 | `SKILL.md`、`references/architecture.md`、`references/extension.md` |

### 核验

- 子模块已切到 `dsh-v0.4.0-rc.1`（`a27af8b2726eccfcbdbffc1c79b5100248bb81bc`），因 GitHub 网络不可达，从本地 fork 的 `dsh-v0.4.0-rc.1` tag 抓取对象后 checkout。
- 对 rc.1 完整源码/文档（本地 fork 工作区）重新扫描技能中的标识符、CLI flag、环境变量与本地路径；工具目录 84 个工具名核对通过。
- 新增校验点：核查 `diff rc.5 rc.1` 中所有新增/删除/修改文档，并把工作区、会话搜索、Forge、Agent 工厂、压缩、凭据与 CUA 等变更写入各参考文件。

## v0.3.0-rc.5 同步记录（2026-12-25）

从 `dsh-v0.3.0-rc.2` 同步到 `dsh-v0.3.0-rc.5`，跨 109 个 commit。`docs/` 中文页 7 个文件变更（+139/−26），新增 3 个升级指南、1 个新服务（`ctx.appCastOverlays`）。

| 变更 | 说明 | 落点 |
| --- | --- | --- |
| **自动电脑操作默认开启** | `ui-cua.enabled` 默认由 `false` 改为 `true`（macOS/Windows 加载原生提供方、窗口预览与 `cua`/`cua_run_code`）；要关闭在 profile/home patch 设 `- id: ui-cua` / `config: { enabled: false }` 或用插件页开关；应用授权与系统输入限制不变 | `SKILL.md`、`references/cli.md`、`references/user-guide.md`、`references/docs-map.md`、`references/architecture.md` |
| **电脑操作默认提供 `computer-use` skill** | 原生提供方 `offerSkill` 默认由 `false` 改为 `true`；内置 skill 优先于用户目录/自定义目录同名 skill，项目内同名 skill 仍优先；关闭设 `offerSkill: false`（补丁会替换整个条目 config，需保留其他设置） | `SKILL.md`、`references/user-guide.md`、`references/cli.md`、`references/docs-map.md` |
| **聊天模式工具收窄** | 内置 `chat` 预设（Web/Desktop/`sdk-preset`）通过 `tool-registry-native` 的 `allow: [web_search, web_fetch]` 把可调用工具限制为可用网页工具，其他调用返回 `UNKNOWN_TOOL`；省略常规 `Current working directory` 提示 | `SKILL.md`、`references/cli.md`、`references/docs-map.md` |
| **工作目录运行时上下文 `required`** | `dsh-working-directory-context` 新增 `required` 配置（默认 `true`）；预设省略目录行时设 `required: false` 并把 persona 的 `includeRuntimeContext` 设为 `false` | `references/architecture.md` |
| **阻塞式问题 `timeoutMs`** | `ask()` 的阻塞请求可带 `timeoutMs`（1–2147483647 整数，与 `wait` 互斥）；Host 给出 `timeout.id`，所有者用 `watchTimeout` 观察剩余时长（观察或断连不暂停计时）或 `holdTimeout` 永久取消；到期以 `ASK_TIMED_OUT` 拒绝、Turn 不受影响 | `references/architecture.md`、`references/extension.md` |
| **应用投屏叠加层服务** | 新增 `ctx.appCastOverlays`（`register(source)` 返回仅注销该源的 disposer，每键一个所有者）；客户端在 `app-cast.overlay` slot 按注册顺序叠在预览视频上，不接收鼠标输入 | `references/architecture.md` |

核验：377 个反引号标识符全部能在 rc.5 源码/文档中找到；25 个 CLI flag、19 个环境变量有效；49 个本地路径引用除 3 处注明「已移除」的历史说明外全部存在；`docs/` 在 rc.2→rc.5 间无文件删除，工具目录 86 个工具名不变。

## v0.3.0-rc.2 废弃内容清理（2026-12-25）

对照 rc.2 完整源码（`~/workspace/fork-pj/deepseek-harness` 的 `dsh-v0.3.0-rc.2` tag）逐项核对了技能中约 360 个标识符与路径，清理了以下已不存在或过时的内容：

| 文件 | 原内容 | 修正 |
| --- | --- | --- |
| `references/extension.md` Web 设置卡片 | `installSettingsSection`、`ctx.settingsScope`、`settings.plugin.item` 旧 API | 改为即时配置表单机制：`Config` schema `.volatile()` + `Volatile<T>`、`ctx.configForms.get(entryId)`/`set`/`unset`/`mutate`/`whileServed`、`settings.section` 列表 slot、`form.state`/`form.mutate(operations, expectedRevision)` |
| `references/architecture.md` IM 自动化 | `defaultDispatch` | 改为机器人接纳规则的 `access.dispatch`（`dispatch` 需指定 agent 预设、模型路由与绝对工作目录） |
| `references/cli.md` `--from-default-profile` | 复制「bundle 列表和 `patchReload`」 | 只复制模板的 bundle 列表；目标 profile 会被随附模板全新副本替换 |
| `references/cli.md` HMR 说明 | 按 `patchReload` 设置处理 | 取决于 profile 是否启用 `dsh-hmr`（`web`/`sdk-preset` 启用） |
| `references/docs-map.md` | `packages/credentials/deepseek-account/` | 已迁至 `packages/account/deepseek-account/`（0.2.3-alpha.1 起） |
| `references/docs-map.md` | `apps/cli/config/agent-presets/` | 已改为 `packages/bundle/web-app/presets/` |
| `references/docs-map.md` Web 搜索 | 默认提供方为 `deepseek-search-api` | rc.2 基础组合不设 `searchProvider`，按模型路由自动选择（`deepseek-official`/`deepseek-account` 路由用 `deepseek-official`，其他用 `deepseek-search-api`） |
| `SKILL.md`、`references/cli.md` 内置模式段 | 只列标准/PTC/极简/创造四种 | 补齐五个随附 preset 的 id 与名称对应：`standard` 标准 / `chat` 聊天 / `ptc` PTC / `minimal` 极简 / `cordis` 创造，并注明 `standard` 与 `cordis` 提供 `cordis_inspect` |

核验：重新扫描后 366 个反引号标识符全部能在 rc.2 源码/文档中找到；docs-map 中引用的本地路径均存在；25 个 CLI flag 与 19 个环境变量均有效。
有意保留的历史说明（注明已移除/改名）：`dsh-cua-bundle`、`dsh-experimental-schedule-bundle`、`dsh-experimental-agent-team-profile`、`dsh-tool-executor-native`、`dsh-tool-office`、`schedule_update`/`schedule_delete`、`office_*`、`module-graph`/`graph-atlas`/`event-producer-consumer`、`settings.yaml`。

## v0.3.0-rc.2 同步记录（2026-12-16）

从 `dsh-v0.2.2-rc.4` 同步到 `dsh-v0.3.0-rc.2`，跨 5073 个 commit（含 0.2.3 线与 0.3.0 线）。
`docs/` 下中文页 259 个文件、+11973 / −1727；新增 140 个升级指南、5 个新子系统页与 6 个 `core-guidelines` 规范页。

### 已纳入技能

| 变更 | 影响面 | 落点 |
| --- | --- | --- |
| **Node 要求升到 `^24.22.3 || >=26.13.1`**（0.2.3-alpha.2；指南目录 v0.2.3-alpha.1 指示下一版本） | 所有安装方式、CI | `SKILL.md` 安装段与排错、`references/cli.md` |
| **工具清单变化**：新增 19 个工具（`change_host`、`list_host`、`cordis_inspect`、`document_*`、`enter_worktree`/`exit_worktree`、`im_*` 7 个、`list_session`、`list_workspace`、`session_send_message`），移除 8 个（`cordis_inspect_list`、`cordis_inspect_query`、`create_worktree`、`office_*`、`propose_action`、`working_directory`） | 用户与扩展开发 | `SKILL.md` 排错、`references/architecture.md` |
| **Office 工具改名**：`@deepseek-ai/dsh-tool-office` → `@deepseek-ai/dsh-tool-document`，`office_render/convert/recalculate` → `document_render/convert/recalculate`（`ctx.officeKit` 服务名不变）；内置 `office-docx`/`office-pptx`/`office-xlsx` 技能合并为单个 `office`（0.2.3-alpha.1；指南目录 v0.2.2-rc.5） | 用户、扩展开发 | `SKILL.md`、`references/architecture.md`、`references/docs-map.md` |
| **Schedule 已随 `@deepseek-ai/dsh-web-app` 内置**（`schedule` + `ui-schedule`；旧 `dsh-experimental-schedule-bundle` 在 0.2.2 已移除） | 用户 | `SKILL.md`、`references/cli.md`、`references/architecture.md`、`references/extension.md`、`references/user-guide.md`、`references/docs-map.md` |
| **随附 preset 共五个**：`standard`、`chat`、`ptc`、`minimal`、`cordis`（`chat` 自 0.3.0-alpha.1 新增，适合纯对话）；`minimal`/`chat` 不声明 `schedule_*` 工具 | 用户 | `SKILL.md`、`references/user-guide.md` |
| **工具执行器改根注册表**（0.2.3-alpha.3；指南目录 v0.2.3-alpha.2）：`tool-registry-native/ptc` 取代 `tool-executor-*`，`ctx.tools.setRoot()` 取代 `setExecutor()`；`AgentToolRegistry` 与 `ToolStep`；`ToolDefinition.guidance` | 扩展开发 | `SKILL.md`、`references/architecture.md`、`references/extension.md` |
| **Node PTC 默认 persistent-in-memory + scoped REPL**（0.2.3-alpha.1；指南目录 v0.2.2-rc.5） | 用户、扩展开发 | `SKILL.md`、`references/cli.md`、`references/extension.md` |
| **`apply_patch` 默认跟随 `edit`**（0.2.3-alpha.3；指南目录 v0.2.3-alpha.2） | 用户、扩展开发 | `references/extension.md` |
| **会话数据拆包**（0.2.3-alpha.4；指南目录 v0.2.3-alpha.3）：`@deepseek-ai/dsh-session-data`（库）+ `-persisted`（provider），`@deepseek-ai/dsh-session-store` 提供 `ctx.sessions`；`@deepseek-ai/dsh-session` 变为纯库；旧静态工厂移除；`ctx.sessionData.create/open/fork` | 扩展开发、排错 | `SKILL.md`、`references/architecture.md`、`references/cli.md`、`references/extension.md` |
| **会话投影状态注册在 `ctx.sessionData`**（0.3.0-alpha.1；指南目录 v0.2.3-alpha.4）；`getProjections()` 取代弃用的 `snapshot()`/`snapshotData()`；移除 `evaluateState` 与 checkpoint 方法 | 扩展开发 | `SKILL.md`、`references/architecture.md`、`references/cli.md` |
| **会话格式发布基线更正**：`latestReleasedVersion: 4`（证据 `dsh-v0.2.0-rc.2`），此前技能误记为 3 | 扩展开发 | `SKILL.md`、`references/architecture.md`、`references/cli.md` |
| **Web 与 Desktop 客户端运行 React 19**（0.2.3-alpha.3；指南目录 v0.2.3-alpha.2）；手工构造 Slot props 必须提供 `useTheme` 等 | Web 扩展开发 | `references/extension.md` |
| **消息反馈只接受活跃 Session**（0.2.3-alpha.4；指南目录 v0.2.3-alpha.3） | 扩展开发 | `references/extension.md` |
| **`list_agents` 返回 `{ running, limit, agents }`**（0.2.3-alpha.1；指南目录 v0.2.2-rc.5） | 用户、扩展开发 | `SKILL.md`、`references/extension.md`、`references/architecture.md` |
| **模型配置更新**：自定义 provider 写在 `cordis.patch.yml`（非 `settings.yaml`）；部署方 home patch 提供 provider；`defaultInput`、`reasoningEfforts: false`；推理等级默认三档；`imageMaxBytes` → `imageTargetBytes`；模型页 UI 改名（「模型」一节、更换/清除 API 密钥、折叠行拖动） | 用户、扩展开发 | `SKILL.md`、`references/cli.md`、`references/extension.md`、`references/user-guide.md`、`references/docs-map.md` |
| **新增子系统**：`exec-host`（0.3.0-rc.1 起；原名 environment，0.2.3-alpha.4 文档改名；`ctx.execHosts`；`list_host`/`change_host`）、`im`（IM 自动化，`im_*` 7 工具）、`account`（DeepSeek 账号与请求凭据）、`read-aloud`、`shared-texture` | 扩展开发 | `references/architecture.md`、`references/docs-map.md`、`SKILL.md` |
| **新增用户功能**：跨 Session 消息 `session_send_message`（0.2.3-alpha.1 起；Web 组合默认 `disabled: true`，`tool-session-control` 行开启）、自动电脑操作移入内置插件配置（0.3.0-rc.2 起；`ui-cua.enabled` 默认关闭，`cua-bundle` 移除）、DeepSeek 对话导入、`sdk-preset`/`cua-mcp` 随附 profile | 用户 | `SKILL.md`、`references/cli.md`、`references/user-guide.md`、`references/docs-map.md` |
| **会话日志上传默认只发往 `deepseek.com` 及其子域名**；`DSH_SESSION_LOG_ALLOW_CUSTOM_ENDPOINTS` 可显式允许网关 | 用户、隐私 | `references/cli.md` |
| **新增 `core-guidelines` 六页**、`docs/user/session-control`、`docs/user/guide/computer-use{,-mcp}`、`deepseek-chat-import`、卸载指南 | 文档索引 | `references/docs-map.md` |
| **Forge 新增 GitLab 提供方 `@deepseek-ai/dsh-forge-gitlab`** | 扩展开发 | `SKILL.md` |

### 一并修正（此前同步遗漏的过时事实）

- `settings.yaml` 早在 rc.4 前就已被 profile 的 `cordis.patch.yml` 取代（rc.4 文档中已无 `settings.yaml`），本次修正。
- `latestReleasedVersion` 在 rc.4 时已是 4，此前技能写作 3。
- Schedule 可选 bundle 早在 0.2.2 就已移除、改为 Web 内置，此前技能仍写「随包可选 bundle 默认关闭」且保留旧工具名 `schedule_update`/`schedule_delete`。
- 原技能写「内置智能体模式包括标准/PTC/极简/创造模式」，实际随附 preset 为 `standard`/`chat`/`ptc`/`minimal`/`cordis`；补 `chat` preset。

### 有意未纳入

- 140 份逐版本升级指南的正文：技能定位是使用与扩展指南，不复制迁移清单；在 `docs-map.md` 给出目录入口。
- `docs/persistence-changes/`（19 页）：面向维护者的会话格式内部迁移记录。
- `docs/subsystems/forge.zh.md`（+1473）等内部契约细节：只记能力 seam 与服务名。
- `docs/subsystems/*.zh.md` 的生成型 Cordis API 目录与 `config-catalog`/`tool-catalog` 的逐字段细节（`module-graph`、`graph-atlas`、`event-producer-consumer` 在 0.3.0-rc.2 已从 docs/ 移除）。

## v0.2.2-rc.4 同步记录（2026-11-18）

从 `dsh-v0.2.2-rc.1` 同步到 `dsh-v0.2.2-rc.4`。`docs/` 下中文页 99 个文件、+3317 / −474，
新增 60+ 个升级指南与 2 个新页面。

### 已纳入技能

| 变更 | 影响面 | 落点 |
| --- | --- | --- |
| **模型协议增至四种**：新增 `google-generative-ai`（Gemini API） | 用户配置 | `SKILL.md`、`references/cli.md`、`references/docs-map.md` |
| **Office 提供方改名**：`dsh-office-to-pdf` → `dsh-office-kit`，`ctx.officeToPdf` → `ctx.officeKit`，服务支持渲染/转换/重算 | 扩展开发 | `references/architecture.md`、`references/docs-map.md` |
| **Agent Teams 重构**：从「实验性 roster + 邮箱」改为「子代理树共享任务 DAG」，包名去掉 `experimental-`，按根 Session 开关 | 扩展开发、用户 | `SKILL.md`、`references/architecture.md`、`references/extension.md`、`references/cli.md`、`references/docs-map.md` |
| **`interrupt_agent` 默认关闭**：base 与 standard/cordis/ptc preset 设 `config.interrupt: false` | 用户排错、扩展开发 | `SKILL.md`、`references/extension.md` |
| **`LlmError` 构造 code 收窄为 `BuiltinLlmFailureCode`**，自定义 code 需用 `LlmError.fromFailure` | 扩展开发 | `references/extension.md` |
| **Web 搜索默认提供方改为 `deepseek-search-api`**，Exa/Perplexity 移除 | 用户 | `references/docs-map.md` |
| **新增桌面端卸载指南** | 用户 | `references/docs-map.md` |

### 有意未纳入

- `docs/upgrade-guide/` 下的逐版本迁移细节（60+ 页）：技能定位是使用与扩展指南，不复制逐版本迁移清单；需要时按 `docs-map.md` 指引读源文档。
- `docs/persistence-changes/` 的格式变更记录：与技能既有「会话格式 V4 + 相邻迁移链」结论一致，无需展开。
- `plugin-market` 索引格式的字段级调整：属实现细节，技能只保留用户可见的安装路径。

### 发现与修正

- 原文 `references/architecture.md` 把 Agent Teams 记为「公开发布但仍属实验性」、工具包 9 个工具、`spawnTeammate`/`sendMessage` 属 `ctx.agentTeams`——rc.2 起已全部变化：包转正、只剩 4 个任务板工具、成员能力归 `tool-subagent-control`。
- `references/extension.md` 曾建议「不支持的生成字段抛出带稳定错误码的 LlmError」，但构造函数已不收自定义 code，补上 `fromFailure` 写法。

## v0.2.2-rc.1 同步记录（2026-11-05）

从 `dsh-v0.2.1-rc.4` 同步到 `dsh-v0.2.2-rc.1`，跨 2627 个 commit。`docs/` 下中文页（`*.zh.md`）114 个文件、+4804 / −918（60 新增、54 修改）。

### 已纳入技能

| 变更 | 影响面 | 落点 |
| --- | --- | --- |
| **Node.js 要求升到 24.9+**，不再支持 Node.js 22 | 所有安装方式与 CI | `SKILL.md` 安装段与排错段、`references/cli.md` |
| **pnpm 固定版本纠正为 `11.28.5`** | 源码开发 | `SKILL.md`、`references/cli.md`（原文的 `11.7.0` 是更早版本遗留，rc.4 时已是 11.28.5） |
| **Schedule 工具改名**：`schedule_create` / `schedule_list` / `schedule_view` / `schedule_edit`，旧 `schedule_update`、`schedule_delete` 移除 | 提醒功能的全部调用 | `SKILL.md` 关键规则与排错、`references/user-guide.md` 新增「定时提醒」整节、`references/docs-map.md` |
| **提醒语义改为 RFC 5545 重复规则 + 三种投递目标**（当前对话 / 首次新建后复用 / 每次新建），支持暂停、恢复、立即执行和发送记录保留 | 提醒功能 | `references/user-guide.md` |
| **「插件市场」改名为「插件索引」**：bundle 叫「自定义插件索引」，界面文案改为索引；`plugin_market` 工具名与 JSON 格式不变 | 插件索引的浏览与发布 | `references/user-guide.md`、`references/docs-map.md` |
| **索引生成器收紧**：npm 包须未弃用且非 private，Git 组合包须 `package.json` 未设 `"private": true` | 发布索引 | `references/user-guide.md` |
| **模型探测交互变化**：已有模型默认勾选、按钮改为「更新列表」、端点未列出的已配置模型保持不变；新增拖动调整模型顺序 | 模型配置 | `references/user-guide.md` 新增「模型目录的探测与排序」 |
| **新增子系统 forge 与 liveshare** | 扩展开发与新 bundle | `SKILL.md` 关键规则与功能概览、`references/docs-map.md` |
| 新增 `docs/upgrade-guide/v0.2.2-alpha.2/` 13 份迁移指南 | 升级排错 | `references/docs-map.md` 索引行 |

### 一并修正

- `references/docs-map.md`、`references/cli.md`、`SKILL.md` 的版本引用统一为 `0.2.2-rc.1` / `dsh-v0.2.2-rc.1`。
- `SKILL.md` frontmatter 版本 `1.2.0` → `1.3.0`。

### 未纳入

| 目录/项 | 原因 |
| --- | --- |
| `docs/upgrade-guide/v0.2.2-alpha.2/`（13 份） | 逐版本迁移指引，只补索引行，不摘录正文；需要时读子模块 |
| `docs/persistence-changes/`（3 份新增） | 会话持久化格式的内部迁移记录，面向维护者 |
| `docs/subsystems/*.zh.md` 的内部实现改动（tools、filesystem、session-projection、boot、core、session、cordis-api/fiber、llm-streaming、web-server、computer-use 等） | 属面向维护者的类型与服务细节，技能已有对应约束覆盖；只有 forge / liveshare 两个**新增子系统**补了索引 |
| `docs/web-styling.zh.md`、`docs/user/develop/framework/events.zh.md`、`docs/user/develop/practice/dynamic-cordis.zh.md` 的措辞修订 | 无行为变化（events 示例里去掉 `agent/request` 只是举例范围调整，该事件本身未被移除） |
| `docs/subsystems/forge.zh.md`（+1181）全文 | 篇幅过大且是内部契约细节，技能只记录能力 seam 与服务名，需要时读子模块 |

> 技能定位不变：面向使用者的速查与约束提炼，不是源文档镜像。

## v0.2.1-rc.4 同步记录（2026-10-29）

从 `dsh-v0.2.1-rc.2` 同步到 `dsh-v0.2.1-rc.4`。`docs/` 下 15 个文件、+96 / −42，全部变更集中在 rc.3，rc.4 的 `docs/` 无改动。

### 已纳入技能

- `references/cli.md`：DeepSeek 模型列表改为「跟随官方发布列表」与「自定义模型目录」两种来源，补内置兜底目录与每十分钟后台刷新的说明。
- `references/user-guide.md`：新增「DeepSeek 模型列表跟随官方发布（rc.3 起）」一节，覆盖卡片与选择器不一致、恢复默认模型和排查方向。
- `references/extension.md`：新增「客户端 Slots 与『更多』菜单」一节，记录 `sidebar.panellist.actions`、`conversation.session.header.views.actions`、`sidebar.right.tab.guide.actions` 三个 root list 槽位、`active` 与 Pin 状态相互独立、以及内存内收起状态；模型目录发现段落补 `ModelListingConfig` 与账号路由不再依赖 `timeout` 包。
- `references/docs-map.md`：补 `docs/upgrade-guide/v0.2.1-rc.2/new-session-blank-reuse/` 索引行（新会话复用空白 Session）。

### 一并修正

- 版本引用统一为 `0.2.1-rc.4`：`SKILL.md` 正文与末尾来源 tag 原写作 `0.2.0-rc.2` / `dsh-v0.2.0-rc.2`（后者是错误 tag），`references/cli.md`、`references/docs-map.md` 原停留在 `0.2.0-rc.2` / `0.2.1-rc.2`。
- `SKILL.md` frontmatter 版本由 `1.0.5` 对齐到 `1.2.0`（此前与本文档记录的 `1.1.0` 不一致）。

### 未纳入

- 新增包 `client-ui-entry-customization` 与 `module-graph` 的包清单变化属生成型目录，未复制进技能，需要时读子模块 `docs/module-graph.zh.md`。
- `docs/upgrade-guide/v0.2.1-rc.2/new-session-blank-reuse/` 全文未摘录，只在 `docs-map.md` 保留索引。

## v0.2.1-rc.2 同步记录（2026-10-19）

从 `dsh-v0.2.0-rc.2` 同步到 `dsh-v0.2.1-rc.2`，跨越 7 个 tag；`docs/` 下 460 个文件、+46374 / -6970，其中中文（`*.zh.md`）151 个。

### 已纳入技能

新增 `references/user-guide.md`，覆盖两项**用户可感知的新功能**：

| 新功能 | 源页面 | 要点 |
| --- | --- | --- |
| **插件市场** | `docs/user/guide/plugin-market.zh.md`（新增 148 行） | 实验性「自定义插件市场」bundle；JSON 索引源必须 `http:`/`https:` 且不含凭据或 `#`；`http:` 索引任何人可改，不受控网络应使用 `https:`；推荐版本 = 兼容且非预发布的最高版；安装前有来源确认框；索引违规时**拒绝整个索引**并给出违规值的 JSON 路径；参考生成器**只下载读取、从不执行代码** |
| **反向代理后发布 Web UI** | `docs/user/guide/public-deployments.zh.md`（新增 37 行） | `--public-url` 只是**公告**，`--trusted-host` 才**接纳** authority；`--public-url` 归一化为以 `/` 结尾；代理须保留 `Host`、剥离挂载前缀、转发 WebSocket 升级、改写 cookie `Path`；`/ui/` 是唯一入口；authority 不匹配时**每个 API 都 403**；`--tls-cert`/`--tls-key` 相对工作目录解析、**只读一次**、无效则启动失败不回退 HTTP；**公告 URL 与栅栏都不保护监听端口本身**；打印 URL 含进程凭据 |

同步更新：SKILL.md 路由表新增该页；`references/docs-map.md` 索引版本改为 `0.2.1-rc.2` 并新增两行索引。

### 未纳入技能（需时直读子模块）

| 目录 | 原因 |
| --- | --- |
| `docs/persistence-changes/`（13 份新增） | 会话持久化格式的内部迁移记录，面向维护者而非使用者 |
| `docs/upgrade-guide/`（22 份） | 逐版本升级指引，查阅官方即可，静态快照易过期 |
| `docs/defensive-patterns/`（6 份新增） | 开发规范，技能已有「关键规则」覆盖核心约束 |
| `docs/subsystems/*.zh.md`、`docs/user/guide/{providers,github-review,python-sdk,schedule}.zh.md` | 有改动但属小幅修订（如 i18n 时间戳），核心语义未变，已核对 |

> 技能定位是**面向使用者的速查与约束提炼**，不是源文档镜像。上游变动以上述判断为准，若某内部文档开始影响用户行为，再按需提炼。

## 同步流程

首次 clone 后 `pnpm install` 会通过 `prepare` 脚本自动初始化子模块
（浅克隆 + 仅检出 `docs/`）；也可手动执行 `git submodule update --init sources/dsh`。

1. `pnpm start check dsh` 查看当前锁定与上游新 tag。
2. `pnpm start sync dsh <tag|latest>` 移动子模块指针（脚本会自动 `git add`；
   注意 latest 会立即移动指针，非幂等预览）。
3. `cd sources/dsh && git log --oneline <旧sha>..<新sha> -- docs/` 圈定文档差异。
4. 按差异改写 `skills/dsh/SKILL.md` 与 `references/`，更新本文件的
   Pinned tag / Git SHA / Synced / Skill version。
5. 子模块指针与技能改动一并提交。
