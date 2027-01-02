---
title: "S3 Select 怎样处理空输入、缺字段和 NULL"
linkTitle: "S3 Select 记录语义"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO 维护团队"
description: "同一份 JSON 有四条记录，只有两条带数值。沿着读取、聚合、过滤和 CSV 输出，解释每一步如何保留这个区别。"
summary: "同一份 JSON 有四条记录，只有两条带数值。沿着读取、聚合、过滤和 CSV 输出，解释每一步如何保留这个区别。"
tags: [S3 Select, SQL, JSON]
weight: 10
draft: false
url: "/zh/blog/design/select-record-semantics/"
---

四条记录里，第二条没有 `v`，第三条把 `v` 写成了 `null`。客户端要算的是有值样本的平均数，但也要知道总共收到了多少条记录。

```jsonl
{"id":1,"v":10}
{"id":2}
{"id":3,"v":null}
{"id":4,"v":30}
```

| 对 `S3Object s` 的查询         | 结果     | 原因                           |
| ------------------------------ | -------- | ------------------------------ |
| `SELECT COUNT(*)`              | 4        | 每条输入都贡献一行。           |
| `SELECT COUNT(s.v)`            | 2        | 缺字段与显式空值都不计入样本。 |
| `SELECT SUM(s.v), AVG(s.v)`    | 40 和 20 | 平均数的分母也是 2。           |
| `SELECT SUM(COALESCE(s.v, 1))` | 42       | 查询主动为两条记录各补了 1。   |
{.wide .expand}

请结合下列变更和回归用例核对所用构建。

## 读不到下一行时 {#empty}

[读取器](https://github.com/pgsty/silo/blob/4090bba10077403a3ddf124d0f16accc8f130adc/internal/s3select/select.go#L721-L743)原先把空对象的起点也视为越界。现在允许定位到 0，第一次读直接返回 EOF，避免向对象层请求零长度区间。正偏移越界仍然报错。

CSV 读取器要分别处理“最后一行没有换行符”和“根本没有一行”。开启 `FileHeaderInfo=USE` 时，只有表头的文件无论是否以换行结尾，都有零条数据行。空 CSV、空 JSON LINES 和空 JSON DOCUMENT 也一样。`SELECT *` 没有输出，`COUNT(*)` 仍输出一行，值为 0。见 [#472](https://github.com/pgsty/silo/issues/472)、[#481](https://github.com/pgsty/silo/pull/481)。

## 缺字段怎样参与计算 {#missing}

JSON 路径不存在时，求值器产生 `MISSING`。显式的 `null` 产生 `NULL`。两个值仍能用各自的判定表达式区分。[聚合器](https://github.com/pgsty/silo/blob/5a1aa7473dde76b8d136d46da5ccf95ce4502ae5/internal/s3select/sql/aggregation.go#L93)和 [COALESCE](https://github.com/pgsty/silo/blob/5a1aa7473dde76b8d136d46da5ccf95ce4502ae5/internal/s3select/sql/funceval.go#L149)在取值时跳过这两类输入。这样 `MIN` 和 `MAX` 可以从第一个有效样本初始化。`0`、`false` 和空字符串都是有效值。见 [#497](https://github.com/pgsty/silo/issues/497)、[#503](https://github.com/pgsty/silo/pull/503)。

## 为什么不能遇到空值就返回 false {#predicates}

对示例执行 `WHERE NOT (s.v > 15)`，只应选中第 1 行。如果大小比较把缺字段直接变成 false，外层 NOT 会把第 2、3 行也选进来。旧实现还可能已输出部分结果，随后因比较出错而终止。

[#498](https://github.com/pgsty/silo/issues/498)、[#504](https://github.com/pgsty/silo/pull/504) 让大小比较把未知结果保留到布尔表达式求值完毕。`NOT unknown` 仍未知，`false AND unknown` 为假，`true OR unknown` 为真。因此 `WHERE s.v > 15 OR s.id = 2` 选中 2、4。`BETWEEN` 的两个边界只要有一个明确排除候选值，结果就为假。其余情况下，任一未知边界使结果未知。最终 WHERE 只接纳真值。

[大小比较修正](https://github.com/pgsty/silo/blob/f13591ede046b2919f9f66fcba175146c9c5274f/internal/s3select/sql/value.go#L562-L572)保留 `=`、`!=`、`IS` 的原有规则。包含 [#500](https://github.com/pgsty/silo/issues/500) 修正的构建让 `<>` 和 `!=` 使用同一个判断。数组长度不同即不相等，即使短数组与长数组的开头完全一致。回归时要把 `[1]` 和 `[1,2]` 交换位置再比一次。

## 保持一列的边界 {#csv}

`SELECT *` 可以把嵌套对象交给 CSV 输出器。过去该分支只会序列化数组，遇到保存对象键值对的 `jstream.KVS` 时失败。[#473](https://github.com/pgsty/silo/issues/473)、[#482](https://github.com/pgsty/silo/pull/482) 让它先写成 JSON，再由 CSV 写入器处理引号。对于 `{"id":1,"owner":{"name":"ann"}}`，读者按 CSV 解析后得到两列，第二列的内容是 `{"name":"ann"}`。显式选择 `s.id, s.owner` 也得到相同结果。

## 哪些数值可以保留全部数字 {#precision}

[#499](https://github.com/pgsty/silo/issues/499) 可以用两个相邻的 JSON 数字复现。输入 `1234567890123456789` 和 `1234567890123456790`，在[使用浮点数的解码路径](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/internal/s3select/jstream/decoder.go#L437-L448)上，`SELECT *` 会把两个 ID 都输出为 `1234567890123457000`。对象中的原始字节保持不变。

包含修正的构建在 JSON 输入、整数字面量、投影、比较、`IN` 和整数集合的 `MIN`、`MAX` 中保留有符号 64 位整数精度。用任一 ID 过滤时都只能命中一行。CSV 文本可显式使用 `CAST(field AS INT)`。比较前丢失的数字无法靠修改输出格式恢复。

JSON 算术、小数、指数形式、`SUM` 和 `AVG` 仍使用浮点数。JSON 中的 `5` 除以 `2` 得到 `2.5`，Parquet 整数做同样的除法得到 `2`。超过范围或需要保留前导零的标识符宜存为字符串，并用字符串字面量比较。

## 回归入口 {#tests}

```bash
go test ./internal/s3select -run '^Test(SelectWithoutRows|SelectSkipsMissingValues|SelectComparesNullValues|SelectRejectsMismatchedComparisons|JSONNestedObjectCSVOutput|SelectNotEqualOperators|SelectInt64|SelectParquetIntegerArithmetic)$' -count=1
```
