---
title: fnpack
source: https://developer.fnnas.com/docs/cli/fnpack
---

`fnpack` 用于创建飞牛 fnOS 应用项目，并将应用打包为可安装的 `.fpk` 文件。开发者可以在本地开发机使用，也可以在飞牛 fnOS 设备上使用。

## 下载

根据开发机系统下载对应版本：

- **Windows x86**: [fnpack-1.3.3-windows-amd64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-windows-amd64)
- **Linux x86**: [fnpack-1.3.3-linux-amd64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-linux-amd64)
- **Linux ARM**: [fnpack-1.3.3-linux-arm](https://static2.fnnas.com/fnpack/fnpack-1.3.3-linux-arm)
- **macOS Intel**: [fnpack-1.3.3-darwin-amd64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-darwin-amd64)
- **macOS Apple Silicon**: [fnpack-1.3.3-darwin-arm64](https://static2.fnnas.com/fnpack/fnpack-1.3.3-darwin-arm64)

Linux 或 macOS 可安装到系统路径：

```bash
chmod +x fnpack-1.3.3-linux-amd64
sudo mv fnpack-1.3.3-linux-amd64 /usr/local/bin/fnpack
fnpack --help
```

## 创建项目

创建普通应用项目：

```bash
fnpack create <appname>
```

创建不包含桌面入口的服务类项目：

```bash
fnpack create <appname> --without-ui true
```

创建 Docker 应用项目：

```bash
fnpack create <appname> --template docker
```

创建不包含桌面入口的 Docker 服务类项目：

```bash
fnpack create <appname> --template docker --without-ui true
```

Docker 模板会生成 `docker-compose.yaml`、基础资源声明和生命周期脚本框架。打包前需要根据应用实际运行方式检查并调整这些文件。

## 项目结构

```text
myapp/
├── app/
│   ├── ui/
│   │   ├── config
│   │   └── images/
│   └── docker/
│       └── docker-compose.yaml
├── cmd/
│   ├── main
│   ├── install_init
│   ├── install_callback
│   ├── upgrade_init
│   ├── upgrade_callback
│   ├── uninstall_init
│   ├── uninstall_callback
│   ├── config_init
│   └── config_callback
├── config/
│   ├── privilege
│   └── resource
├── wizard/
├── manifest
├── ICON.PNG
└── ICON_256.PNG
```

## 打包项目

在应用目录中执行：

```bash
cd myapp
fnpack build
```

指定其他目录进行打包：

```bash
fnpack build --directory <path>
```

## 打包检查

`fnpack` 会在生成 `.fpk` 前检查必要文件和基础格式。

| 路径 | 类型 | 要求 |
| --- | --- | --- |
| `manifest` | 文件 | 存在，并包含必要字段 |
| `config/privilege` | 文件 | 存在，并使用合法 JSON |
| `config/resource` | 文件 | 存在，并使用合法 JSON |
| `ICON.PNG` | 文件 | 存在 |
| `ICON_256.PNG` | 文件 | 存在 |
| `app/` | 目录 | 存在 |
| `cmd/` | 目录 | 存在 |
| `wizard/` | 目录 | 存在 |
| `app/{desktop_uidir}/` | 目录 | 声明 `desktop_uidir` 时必须存在 |

## 使用建议

- 将打包目录放在应用源码附近，便于版本管理和自动化构建。
- 在发布构建脚本中加入 `fnpack build`。
- 发布前在飞牛 fnOS 测试设备上安装生成的 `.fpk` 并完成基础验证。

## 国际化校验

从 `V1.3.3` 起，打包工具会校验 `i18n/` 目录：

```text
Packing failed. The i18n directory must contain en or en-US file.
```

实测行为（`fnpack` 与 `fygopack` 一致，属同一校验逻辑）：

| `i18n/` 目录 | `manifest` 字段 | 构建结果 |
| --- | --- | --- |
| 不存在 | 字面值（如 `display_name=Notepad`） | ✅ 成功，等价于单语言包 |
| 不存在 | `${common.display_name}` 占位符 | ✅ 成功，但占位符原样打进包内、不会被替换 |
| 存在且含 `en-US` | 占位符 | ✅ 成功，`i18n/` 完整打进 `.fpk` |
| 存在且含 `en`（无 `en-US`） | 占位符 | ✅ 成功，`en` 与 `en-US` 任一即可 |
| 存在但只有 `zh-CN` | 任意 | ❌ 失败：缺 `en`/`en-US` |
| 存在，但占位符引用了不存在的 key | 占位符 | ✅ **构建成功且不报错**（静默故障） |

注意两点：

- **占位符与 `i18n` 的对应关系完全靠人工保证**，工具只检查 `en`/`en-US` 是否存在，不校验占位符能否解析。key 写错也能打包成功，运行时显示为 `${...}` 字面量。
- **占位符不会在打包时展开**：`.fpk` 内保存的仍是 `${common.display_name}` 原文，由系统在安装/展示时按当前语言解析，因此 `i18n/` 必须随包分发。

因此：**不打算做多语言的应用不要创建 `i18n/` 目录**；一旦创建了，`en-US` 就是硬性前提，`zh-CN`、`ja-JP` 只能在其基础上追加。

`desc` 不能为空（`100210 | manifest invalid: desc can not be empty`），若 `desc` 用了占位符，对应 key 必须有值。

国内版文档没有国际化章节，规则来自境外版，见 [国际化](../core-concepts/i18n.md)。

## 打包签名

`V1.3.3` 起 `build` 默认要求开发者签名证书，未配置证书时直接打包会失败：

```text
Packing failed. Developer certificate is not configured.
```

本地调试可用 `--nosign` 跳过签名：

```bash
fnpack build --nosign
```

输出会附带警告，提示未签名包仅供本地调试、不可分发或上架：

```text
WARNING: Building an unsigned package for local debugging. Do not distribute or publish this package.
```

管理证书：

```bash
fnpack cert status                                    # 查看当前证书状态
fnpack cert import -key ./developer.key -crt ./developer.crt
fnpack cert import -crt ./developer.crt               # 已导入过 key 后，仅更新证书
```

也可以在打包时直接指定证书文件，跳过本地证书库：

```bash
fnpack build --key ./developer.key --cert ./developer.crt
```

### 证书要求与常见报错

证书由官方签发，**不是任意自签证书都能用**。实测用 `openssl req -x509` 生成的自签证书会被拒绝：`Invalid certificate.`。常见失败信息：

| 报错 | 原因 |
| --- | --- |
| `Developer certificate is not configured.` | 未导入证书，且未加 `--nosign` |
| `Invalid certificate.` / `Invalid private key.` | 证书或私钥格式不对，或用了自签证书 |
| `Certificate is not valid for app signing.` | 证书不是签发给你这个应用/开发者的签名证书 |
| `certificate is expired` / `certificate is not yet valid` | 证书过期或尚未生效 |
| `private key must be RSA` | 私钥不是 RSA（如误用了 EC / Ed25519 密钥） |
| `stored signing credentials are incomplete; import both key and certificate` | 首次导入只给了 `-crt`，必须同时给 `-key` |

要点：

- **首次导入必须同时提供 `-key` 和 `-crt`**；之后换证书才能只传 `-crt`。
- 私钥必须是 RSA。
- 证书导入后存放在本地证书目录，`build` 默认读取它；`--key`/`--cert` 可临时覆盖。
- 证书校验包含有效期，CI 里长期跑要注意证书过期。

> **口径差异**：国内版更新日志记录 `fnpack V1.3.3` 起支持打包签名，但本文档页未补充签名、证书要求与 `--nosign` 说明；境外版 `fygopack` 文档同样未提及。以上规则与报错来自实际执行 `1.3.3` 二进制验证。

## 跨版本兼容

`fnpack`（国内版）与 `fygopack`（境外版）是同一工具链的不同品牌构建：

- 版本号一致（当前均为 `V1.3.3`），`build`、`create`、`cert` 子命令与参数完全相同，仅帮助文本中的产品名不同。
- **产出的 `.fpk` 格式一致**，两者可互相构建对方模板生成的项目。实测：国内 `fnpack build --nosign` 能成功打包境外 `fygopack create` 生成的项目（含 `i18n/` 目录与占位符 `manifest`），产物内 `i18n/` 完整保留。

因此**只装国内 `fnpack` 即可完成境外版应用打包**，不必额外下载 `fygopack`。需要注意的只是模板差异：

| 差异点 | `fnpack create`（国内） | `fygopack create`（境外） |
| --- | --- | --- |
| `i18n/` 目录 | 不生成 | 生成 `i18n/en-US` |
| `manifest` 的 `display_name`/`desc` | 字面值 | `${common.display_name}` / `${common.desc}` 占位符 |
| 帮助文本中的文档地址 | `developer.fnnas.com` | `developer.fygonas.com` |

用国内 `fnpack create` 生成的项目若要面向境外发布，需自行补 `i18n/en-US` 并把 `manifest` 的用户可见字段改成 `${common.*}` 占位符；反之用 `fygopack` 生成的项目改造成国内单语言包，删掉 `i18n/` 并把占位符改回字面值即可。


---
