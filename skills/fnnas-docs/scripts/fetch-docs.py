#!/usr/bin/env python3
"""
飞牛应用开发文档同步脚本
从 developer.fnnas.com/llms.txt 和 developer.fnnas.com/llms-full.txt
解析并同步 Markdown 文档。llms.txt 作为文档索引，llms-full.txt 提供正文。

文档结构：
- 每篇文档以 "Source: https://developer.fnnas.com/docs/<path>" 或
  "Source: https://developer.fnnas.com/api/<path>" 开头
- 后跟空行、# 标题和正文内容
"""

import urllib.request
import urllib.error
import ssl
import os
import posixpath
import re

# SSL 上下文
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

LLMS_FULL_URL = "https://developer.fnnas.com/llms-full.txt"
LLMS_INDEX_URL = "https://developer.fnnas.com/llms.txt"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# URL 路径到本地保存路径的映射规则
PATH_MAPPING = {
    "guide": "references/guide.md",
}


def fetch_url(url):
    """获取 URL 内容"""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        print(f"  ❌ 获取失败: {e}")
        return None


def resolve_local_path(doc_path):
    """根据文档路径确定本地保存路径"""
    if doc_path in PATH_MAPPING:
        return PATH_MAPPING[doc_path]

    # quick-started/prerequisites -> references/quick-started/prerequisites.md
    # core-concepts/manifest -> references/core-concepts/manifest.md
    # examples/native -> references/examples/native.md
    # cli/fnpack -> references/cli/fnpack.md
    # update-log/20260705 -> references/update-log/20260705.md
    if "/" in doc_path:
        return f"references/{doc_path}.md"

    return f"references/{doc_path}.md"


def rewrite_relative_links(content, doc_path):
    """将内容中的相对链接重写为本地 references/ 路径"""
    # 站点内相对路径：./quick-started/prerequisites.md -> ../quick-started/prerequisites.md
    # ../core-concepts/manifest.md -> ../core-concepts/manifest.md
    def replace_link(m):
        text = m.group(1)
        href = m.group(2)

        # 跳过外部链接和锚点
        if href.startswith("http://") or href.startswith("https://") or href.startswith("#"):
            return m.group(0)

        # 处理 ./xxx.md 相对路径
        if href.startswith("./"):
            href = href[2:]

        # 处理 ../xxx/xxx.md 相对路径，保留原样即可，因为本地目录结构与站点一致
        if href.startswith("../"):
            return f"[{text}]({href})"

        # 处理站点内绝对文档路径。源站的 docs/ 和 api/ 在本地都位于
        # references/ 下，因此根据当前文档位置计算相对路径。
        if href.startswith("/docs/") or href.startswith("/api/"):
            target, separator, anchor = href.partition("#")
            if target.startswith("/docs/"):
                target_path = target[len("/docs/"):]
            else:
                target_path = target[len("/"):]
            target_path = target_path.rstrip("/")
            if target_path.endswith(".md"):
                target_path = target_path[:-3]

            current_file = f"references/{doc_path}.md"
            target_file = f"references/{target_path}.md"
            local_path = posixpath.relpath(
                target_file,
                posixpath.dirname(current_file),
            )
            if separator:
                local_path += f"#{anchor}"
            return f"[{text}]({local_path})"

        # 处理站点图片资源 /img/xxx
        if href.startswith("/img/"):
            return f"[{text}](https://developer.fnnas.com{href})"

        return m.group(0)

    content = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_link, content)
    return content


def parse_index(text):
    """解析 llms.txt，返回索引中声明的本地文档路径集合"""
    paths = set()
    pattern = r"\[[^\]]+\]\((https://developer\.fnnas\.com/(docs|api)/[^)]+)\)"

    for match in re.finditer(pattern, text):
        url = match.group(1).rstrip("/")
        site_path = url.split("developer.fnnas.com/", 1)[1]
        if site_path.startswith("docs/"):
            site_path = site_path[len("docs/"):]
        paths.add(site_path)

    return paths


def parse_docs(text, allowed_paths=None):
    """解析 llms-full.txt，返回 [(doc_path, title, content), ...]"""
    docs = []

    # 按 Source: 行分割，兼容 docs 和 api 两个文档根路径。
    pattern = r"^Source: (https://developer\.fnnas\.com/(docs|api)/([^\s]+?))/?\n\n"
    matches = list(re.finditer(pattern, text, re.MULTILINE))

    for i, match in enumerate(matches):
        url = match.group(1).rstrip('/')
        root = match.group(2)
        source_path = match.group(3).rstrip('/')
        doc_path = source_path if root == "docs" else f"{root}/{source_path}"
        if allowed_paths is not None and doc_path not in allowed_paths:
            continue

        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        section = text[start:end].strip()

        # 提取标题（第一行 # 标题）
        lines = section.split('\n')
        title = doc_path
        content_start = 0

        if lines and lines[0].startswith('# '):
            title = lines[0][2:].strip()
            content_start = 1
        elif lines and lines[0].startswith('## '):
            title = lines[0][3:].strip()
            content_start = 1

        body = '\n'.join(lines[content_start:]).strip()
        body = rewrite_relative_links(body, doc_path)

        docs.append((doc_path, title, body, url))

    return docs


def add_frontmatter(title, source_url):
    """生成 Markdown frontmatter"""
    return f"""---
title: {title}
source: {source_url}
---

"""


# ---- 手工补充片段 ----
#
# 上游文档没写、或只写在境外版/只在二进制里才能验证的内容，按「文件 -> 片段」
# 登记在这里。每次同步都会把片段重新追加到对应文件末尾，避免被覆盖丢失。
# 片段同样是 Markdown，首行建议用二级标题与正文区分。
EXTRA_SECTIONS = {
    "references/cli/fnpack.md": [
        "## 国际化校验\n"
        "\n"
        "从 `V1.3.3` 起，打包工具会校验 `i18n/` 目录：\n"
        "\n"
        "```text\n"
        "Packing failed. The i18n directory must contain en or en-US file.\n"
        "```\n"
        "\n"
        "实测行为（`fnpack` 与 `fygopack` 一致，属同一校验逻辑）：\n"
        "\n"
        "| `i18n/` 目录 | `manifest` 字段 | 构建结果 |\n"
        "| --- | --- | --- |\n"
        "| 不存在 | 字面值（如 `display_name=Notepad`） | ✅ 成功，等价于单语言包 |\n"
        "| 不存在 | `${common.display_name}` 占位符 | ✅ 成功，但占位符原样打进包内、不会被替换 |\n"
        "| 存在且含 `en-US` | 占位符 | ✅ 成功，`i18n/` 完整打进 `.fpk` |\n"
        "| 存在且含 `en`（无 `en-US`） | 占位符 | ✅ 成功，`en` 与 `en-US` 任一即可 |\n"
        "| 存在但只有 `zh-CN` | 任意 | ❌ 失败：缺 `en`/`en-US` |\n"
        "| 存在，但占位符引用了不存在的 key | 占位符 | ✅ **构建成功且不报错**（静默故障） |\n"
        "\n"
        "注意两点：\n"
        "\n"
        "- **占位符与 `i18n` 的对应关系完全靠人工保证**，工具只检查 `en`/`en-US` 是否存在，"
        "不校验占位符能否解析。key 写错也能打包成功，运行时显示为 `${...}` 字面量。\n"
        "- **占位符不会在打包时展开**：`.fpk` 内保存的仍是 `${common.display_name}` 原文，"
        "由系统在安装/展示时按当前语言解析，因此 `i18n/` 必须随包分发。\n"
        "\n"
        "因此：**不打算做多语言的应用不要创建 `i18n/` 目录**；一旦创建了，`en-US` 就是硬性前提，"
        "`zh-CN`、`ja-JP` 只能在其基础上追加。\n"
        "\n"
        "`desc` 不能为空（`100210 | manifest invalid: desc can not be empty`），"
        "若 `desc` 用了占位符，对应 key 必须有值。\n"
        "\n"
        "国内版文档没有国际化章节，规则来自境外版，见 [国际化](../core-concepts/i18n.md)。\n",
        "\n"
        "## 打包签名\n",
        "\n"
        "`V1.3.3` 起 `build` 默认要求开发者签名证书，未配置证书时直接打包会失败：\n"
        "\n"
        "```text\n"
        "Packing failed. Developer certificate is not configured.\n"
        "```\n"
        "\n"
        "本地调试可用 `--nosign` 跳过签名：\n"
        "\n"
        "```bash\n"
        "fnpack build --nosign\n"
        "```\n"
        "\n"
        "输出会附带警告，提示未签名包仅供本地调试、不可分发或上架：\n"
        "\n"
        "```text\n"
        "WARNING: Building an unsigned package for local debugging. Do not distribute or publish this package.\n"
        "```\n"
        "\n"
        "管理证书：\n"
        "\n"
        "```bash\n"
        "fnpack cert status                                    # 查看当前证书状态\n"
        "fnpack cert import -key ./developer.key -crt ./developer.crt\n"
        "fnpack cert import -crt ./developer.crt               # 已导入过 key 后，仅更新证书\n"
        "```\n"
        "\n"
        "也可以在打包时直接指定证书文件，跳过本地证书库：\n"
        "\n"
        "```bash\n"
        "fnpack build --key ./developer.key --cert ./developer.crt\n"
        "```\n"
        "\n"
        "### 证书要求与常见报错\n"
        "\n"
        "证书由官方签发，**不是任意自签证书都能用**。实测用 `openssl req -x509` 生成的自签证书"
        "会被拒绝：`Invalid certificate.`。常见失败信息：\n"
        "\n"
        "| 报错 | 原因 |\n"
        "| --- | --- |\n"
        "| `Developer certificate is not configured.` | 未导入证书，且未加 `--nosign` |\n"
        "| `Invalid certificate.` / `Invalid private key.` | 证书或私钥格式不对，或用了自签证书 |\n"
        "| `Certificate is not valid for app signing.` | 证书不是签发给你这个应用/开发者的签名证书 |\n"
        "| `certificate is expired` / `certificate is not yet valid` | 证书过期或尚未生效 |\n"
        "| `private key must be RSA` | 私钥不是 RSA（如误用了 EC / Ed25519 密钥） |\n"
        "| `stored signing credentials are incomplete; import both key and certificate` | 首次导入只给了 `-crt`，必须同时给 `-key` |\n"
        "\n"
        "要点：\n"
        "\n"
        "- **首次导入必须同时提供 `-key` 和 `-crt`**；之后换证书才能只传 `-crt`。\n"
        "- 私钥必须是 RSA。\n"
        "- 证书导入后存放在本地证书目录，`build` 默认读取它；`--key`/`--cert` 可临时覆盖。\n"
        "- 证书校验包含有效期，CI 里长期跑要注意证书过期。\n"
        "\n"
        "> **口径差异**：国内版更新日志记录 `fnpack V1.3.3` 起支持打包签名，但本文档页未补充签名、"
        "证书要求与 `--nosign` 说明；境外版 `fygopack` 文档同样未提及。以上规则与报错来自实际执行 "
        "`1.3.3` 二进制验证。\n"
        "\n"
        "## 跨版本兼容\n"
        "\n"
        "`fnpack`（国内版）与 `fygopack`（境外版）是同一工具链的不同品牌构建：\n"
        "\n"
        "- 版本号一致（当前均为 `V1.3.3`），`build`、`create`、`cert` 子命令与参数完全相同，仅帮助文本中的产品名不同。\n"
        "- **产出的 `.fpk` 格式一致**，两者可互相构建对方模板生成的项目。实测：国内 `fnpack build --nosign` "
        "能成功打包境外 `fygopack create` 生成的项目（含 `i18n/` 目录与占位符 `manifest`），产物内 `i18n/` 完整保留。\n"
        "\n"
        "因此**只装国内 `fnpack` 即可完成境外版应用打包**，不必额外下载 `fygopack`。需要注意的只是模板差异：\n"
        "\n"
        "| 差异点 | `fnpack create`（国内） | `fygopack create`（境外） |\n"
        "| --- | --- | --- |\n"
        "| `i18n/` 目录 | 不生成 | 生成 `i18n/en-US` |\n"
        "| `manifest` 的 `display_name`/`desc` | 字面值 | `${common.display_name}` / `${common.desc}` 占位符 |\n"
        "| 帮助文本中的文档地址 | `developer.fnnas.com` | `developer.fygonas.com` |\n"
        "\n"
        "用国内 `fnpack create` 生成的项目若要面向境外发布，需自行补 `i18n/en-US` 并把 `manifest` 的"
        "用户可见字段改成 `${common.*}` 占位符；反之用 `fygopack` 生成的项目改造成国内单语言包，"
        "删掉 `i18n/` 并把占位符改回字面值即可。\n",
    ],
    "references/api/authorization/user-access.md": [
        "## 补充说明（来自境外版）\n"
        "\n"
        "- 文档推荐使用 `pickUserFile`，它会在用户选择目录或文件后自动完成授权。"
        "`pickFile` 仅为兼容而保留，**不会自动完成授权**，不要在新应用中使用。\n",
    ],
    "references/core-concepts/framework.md": [
        "## 国际化目录（来自境外版）\n"
        "\n"
        "- **`i18n`**：用户可见文本的多语言文件。可选目录；一旦存在，`en-US` 为必需项，"
        "另可按需提供 `zh-CN`、`ja-JP`。详见 [国际化](./i18n.md)。\n"
        "\n"
        "> 国内版文档没有该目录说明，本条来自境外版。国内版应用一般不需要 `i18n/`。\n",
    ],
    "references/update-log.md": [
        "## 补充记录：本篇口径说明\n"
        "\n"
        "- 本页同步自国内版文档。境外版 `developer.fygonas.com` 没有更新日志，"
        "只有一个初始发布公告，因此**更新历史只能从国内版获取**。\n"
        "- 国内版更新日志提到的能力不一定写进了对应的文档页。例如 `V1.3.3` 的打包签名"
        "只有一句更新记录，签名参数（`cert`、`--nosign`、默认强制签名）由实测补充，"
        "见 [fnpack](./cli/fnpack.md#打包签名)。\n"
        "- 查询某能力是否可用时，更新日志与文档页需要对照看：日志说明「何时引入」，"
        "文档页说明「怎么用」。\n",
    ],
}


def append_extra_sections(file_path, content):
    """把登记的手工补充片段追加到文件末尾（位于结尾分隔线之前）"""
    sections = EXTRA_SECTIONS.get(file_path)
    if not sections:
        return content

    stripped = content.rstrip("\n")
    trailer = ""
    # 上游文档普遍以 `---` 结尾，补丁应插在它之前，避免分隔线夹在正文中间
    if stripped.endswith("\n---") or stripped.endswith("\n\n---"):
        idx = stripped.rfind("\n---")
        trailer = "\n\n---\n"
        stripped = stripped[:idx].rstrip("\n")

    content = stripped + "\n\n"
    for section in sections:
        content += section.strip("\n") + "\n\n"
    return content.rstrip("\n") + "\n" + trailer if trailer else content


def main():
    # 脚本位于 scripts/ 目录下，工作目录应为技能根目录
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(base_dir)

    print("📚 开始同步飞牛应用开发文档")
    print(f"   索引: {LLMS_INDEX_URL}")
    print(f"   正文: {LLMS_FULL_URL}")
    print("=" * 50)

    index_text = fetch_url(LLMS_INDEX_URL)
    allowed_paths = None
    if index_text:
        allowed_paths = parse_index(index_text)
        if not allowed_paths:
            print("  ❌ llms.txt 未解析到文档，停止同步以避免清空或写入错误内容")
            return
        print(f"   索引文档: {len(allowed_paths)} 篇")
    else:
        print("  ⚠️ llms.txt 获取失败，将回退为同步 llms-full.txt 中的全部文档")

    text = fetch_url(LLMS_FULL_URL)
    if not text:
        return

    docs = parse_docs(text, allowed_paths)
    total = len(docs)
    success = 0
    failed = []

    print(f"\n📝 解析到 {total} 篇文档")

    for doc_path, title, body, url in docs:
        file_path = resolve_local_path(doc_path)
        print(f"\n📄 [{success + 1}/{total}] {doc_path}")
        print(f"   保存: {file_path}")

        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            content = add_frontmatter(title, url) + body + '\n'
            content = append_extra_sections(file_path, content)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            print(f"  ✅ 成功 ({len(content)} 字符)")
            success += 1
        except Exception as e:
            print(f"  ❌ 失败: {e}")
            failed.append(doc_path)

    print("\n" + "=" * 50)
    print(f"📊 同步完成:")
    print(f"   ✅ 成功: {success}/{total}")
    if failed:
        print(f"   ❌ 失败: {len(failed)}")
        for f in failed:
            print(f"      - {f}")
    else:
        print(f"   🎉 全部成功!")


if __name__ == "__main__":
    main()
