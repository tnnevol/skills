# 文档（doc）

禅道文档接口分两代，差异很大：

| 版本 | 能力 | 适用 |
| --- | --- | --- |
| v1 | 只读：`/v1/doclibs`、`/v1/docs`、`/v1/doc/{id}` | 22.1 及更早 |
| v2 | 空间/文档库/文档的读、建、改、删 | 22.5+（`minVersion: 22.5`） |

> 22.1 的 `/v2/doc/*` 路由会返回 **HTTP 200 + 空响应**，不要当成“创建成功”。
> CLI 在创建/修改前会读取 `/?mode=getconfig`：低于 22.5（biz13.5/max8.5/ipd5.5）会直接提示版本不足，不会请求接口、也不会删除重建。

## 读取

```bash
# v1：文档库（type=product/project/custom/mine）
chandao-cli doc libs --type product --object-id 1

# v1：文档列表 / 详情
chandao-cli doc list --lib 2
chandao-cli doc get --id 10

# v2：空间/库/文档
chandao-cli doc spaces --type product
chandao-cli doc libs --type product --object-id 1
chandao-cli doc list --type product --object-id 1 --lib 2
chandao-cli doc get --id 10
```

## 创建 / 修改（v2）

```bash
chandao-cli doc create \
  --type product --object-id 1 --lib 2 \
  --title "接口说明" \
  --content-file ./doc.html

chandao-cli doc update --id 10 \
  --title "接口说明 v2" \
  --content-file ./doc.html
```

> **编辑文档不要用「删除 + 重建」**：`doc update` 走 `PUT /v2/doc/docs/{docID}`，会保留文档 ID、附件、历史和链接，只递增内容版本；删除重建会换 ID，附件/链接/历史全部断掉。

### 正文必须是 HTML，CLI 不做转换

禅道文档的 `contentType=html` 只是把内容原样保存，不会把 Markdown 转成 HTML。所以：

- **Agent 必须先自己把 Markdown / 纯文本转换成 HTML 片段**，再调用 `doc create/update`；
- CLI 不再提供 `--content-type doc`，也不会做 Markdown→HTML；
- 传入的内容必须含 HTML 标签，否则 CLI 直接报错：

  ```text
  文档正文必须是 HTML 片段；CLI 不做 Markdown→HTML 转换。
  ```

- 直接传 `# 标题`、`- 列表` 这类 Markdown，禅道会原样保存，页面不会渲染成标题和列表。

## 图片：必须上传到文档附件库

`doc create/update` 会扫描正文中的本地图片并自动处理：

- HTML：`<img src="./images/a.png">`
- 远程 URL（`http(s)://`、`file-read-*`、`fileID=`）保持原样。
- Markdown 图片语法 `![alt](path)` 不再处理；正文已经是 HTML，图片也必须写成 `<img>`。

处理流程：

1. 创建文档拿到 `docID`（创建时先用原始正文）；
2. 对每个本地图片调用 `POST /v2/files`，带上 `objectType=doc`、`objectID=<docID>`，把文件写入文档附件库；
3. 用返回的 `url` 替换正文里的本地路径；
4. `PUT /v2/doc/docs/{docID}` 保存最终正文。

如果实例不支持 `objectType=doc`，上传会报错；不要改用 v1 无绑定上传（图片不会进文档附件库），也不要把本地路径直接写进正文。

## 22.1 怎么办

- 读取：用上面的 v1 命令；
- 写入：22.1 没有文档写接口，CLI 会先读站点版本并提示“低于 22.5”；用 Web 界面**编辑原文档**（不要删除重建）；
- 升级到 22.5+ 后即可用 v2 全量命令。
