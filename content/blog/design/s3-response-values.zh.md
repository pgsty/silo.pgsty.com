---
title: "一次 S3 请求的结果，下一次请求能用吗？"
linkTitle: "S3 响应与回读"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO 维护团队"
description: "从加密 POST 的 ETag、COPY 的 Expires 和稀疏分片编号出发，用下一次请求检验服务端返回的值。"
summary: "从加密 POST 的 ETag、COPY 的 Expires 和稀疏分片编号出发，用下一次请求检验服务端返回的值。"
tags: [S3 API, 对象元数据, 分片上传]
weight: 10
draft: false
url: "/zh/blog/design/s3-response-values/"
---

浏览器上传成功，随后用响应里的 ETag 发起条件 GET，服务端却返回 412。即使两次请求之间没人改过对象，也可能出现这种结果。问题出在上传响应中有三个位置可以携带 ETag，其中只有一个使用了客户端可见的值。

请核对所用构建是否包含下列变更。每一项都可以用后续请求验证。

## 一个上传结果只有一个对外 ETag {#post}

加密上传完成后，内部对象信息里的 ETag 可能与客户端在 HEAD 上看到的值不同。[表单上传处理器](https://github.com/pgsty/silo/blob/a39fb49c27968596817560bf14463c8d9434d0c2/cmd/bucket-handlers.go#L1769-L1844)已经算出了响应头需要的 ETag。201 的 XML 和 303 跳转 URL 却重新从 `objInfo.ETag` 取值。只检查响应头会漏掉这两个出口。

[#515](https://github.com/pgsty/silo/issues/515)、[#516](https://github.com/pgsty/silo/pull/516) 让三个出口复用同一个值，各自只负责引号和编码。回归测试覆盖 SSE-S3、SSE-KMS、SSE-C 和桶默认加密。验证时使用同一密钥条件、保持对象不变，并解析 XML 或 URL 后再比较。

1. 记录 POST 响应的 ETag 头，以及 201 XML 的 `ETag` 或 303 的 `etag` 参数。
2. 对同一个对象做 HEAD，比较三个来源的值。
3. 把响应正文或重定向参数给出的值原样作为 `If-Match` 请求 GET，预期成功。

客户端应把 ETag 当作不透明的条件值。重定向目标请预留 `etag` 参数名，避免与原有同名参数冲突。

## 空对象的条件读取 {#conditions}

在包含 [#462](https://github.com/pgsty/silo/issues/462) 修正的构建中，`GetObjectAttributes` 请求空对象的大小时，响应包含 `<ObjectSize>0</ObjectSize>`。如果只请求 ETag，响应省略大小字段。

这个 ETag 可以用于 GET 和 HEAD。按 [#469](https://github.com/pgsty/silo/issues/469) 的修正，`If-Match` 要求强匹配，`If-None-Match` 可以弱匹配。重复字段与逗号分隔的列表效果相同，引号内的逗号属于标签本身。

对空对象请求 `Range: bytes=-1` 时，若 `If-Match` 失败，即使 `If-None-Match` 含当前标签，也返回 412。前一项通过后，缓存命中返回 304。只有仍需读取最后一个字节时才返回 416。无条件完整读取返回 200。

## COPY 时谁决定缓存日期 {#expires}

SILO 把 HTTP `Expires` 解析到 `ObjectInfo.Expires` 并从普通元数据映射里移除。只复制这张映射，会保留 `Cache-Control` 却丢失日期。[#513](https://github.com/pgsty/silo/issues/513)、[#514](https://github.com/pgsty/silo/pull/514) 在[选取复制元数据](https://github.com/pgsty/silo/blob/407bcc86bdc0704a4104586ff0ca2226ac804afa/cmd/object-handlers.go#L2124-L2142)时补回源对象的有效日期。

| 请求                                | 通过 HEAD 回读目标的 `Expires`           |
| ----------------------------------- | ---------------------------------------- |
| 省略元数据指令，或显式 `COPY`       | 沿用源日期。源对象没有这个头时保持缺省。 |
| 只替换标签，或只改变存储类别        | 仍沿用源日期。标签指令独立于元数据指令。 |
| `x-amz-metadata-directive: REPLACE` | 使用请求给出的日期。省略时移除原日期。   |
{.wide .expand}

这个日期控制 HTTP 缓存。生命周期规则另行决定对象何时过期。此前复制时已经丢失的日期需要从可信来源恢复。

## 分片编号与位置 {#parts}

假设对象按编号 1、3、7 完成分片上传。客户端要求 `partNumber=3` 时，直接取数组第三项会读到第 7 片。即使请求成功，数据也错了。[#511](https://github.com/pgsty/silo/issues/511)、[#512](https://github.com/pgsty/silo/pull/512) 让[范围计算](https://github.com/pgsty/silo/blob/42e944d6352a968527e473a1e0af0ab6dc8e5257/cmd/object-api-utils.go#L686-L729)与校验和查询按实际编号查找。

- 上传期间，`ListParts` 的 `part-number-marker=2` 应从 3 开始。游标即使落在空洞中也能继续，见 [#460](https://github.com/pgsty/silo/issues/460)、[#455](https://github.com/pgsty/silo/pull/455)。
- 上传完成后，GET 与 HEAD 请求第 3 片都应得到 206，范围和长度对应第二段，GET 还要核对正文。请求缺失的第 2 片应得到 416。无法解析的编号另按 400 处理，见 [#518](https://github.com/pgsty/silo/pull/518)。

[分片测试](https://github.com/pgsty/silo/blob/42e944d6352a968527e473a1e0af0ab6dc8e5257/cmd/object-handlers_test.go#L4675-L4839)为各片准备不同的数据，在普通、压缩和 SSE-C 路径上核对结果。使用相同字节的等长分片会掩盖错读。

## ZIP 续页从哪里开始 {#zip}

ZIP 中有 `dir/a`、`dir/b` 和 `z.txt` 时，以 `/` 分组、每页取一项。第一页返回 `dir/`，把响应里的游标原样传回，第二页应只返回 `z.txt`。修正 [#474](https://github.com/pgsty/silo/issues/474) 时，先跳过已返回的分组，再判断本页是否已满。取公共前缀要包含完整分隔符。`è` 和 `é` 的 UTF-8 首字节相同，截取一个字节会把不同的键误归到同一组。

## 回归入口 {#tests}

```bash
go test -tags kqueue,dev ./cmd -run '^Test(PostPolicyEncryptedUploadETag|APIGetObjectAttributesEmptyObjectSize|APIEmptyObjectSuffixRange|CheckPreconditionsETagList|CheckPreconditionsOrder|APICopyObjectExpires|APIGetObjectPartNumberGaps|MissingPartChecksum|ListObjectPartsSparseMarker)$' -count=1
go test -tags kqueue,dev ./cmd -run '^TestListObjectsV2InArchive(CommonPrefixPages|UTF8Delimiter)$' -count=1
```
