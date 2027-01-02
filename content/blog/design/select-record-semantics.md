---
title: "How S3 Select handles empty input, missing fields and NULL"
linkTitle: "S3 Select record semantics"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO Maintainers"
description: "Four JSON records contain two numeric samples. Follow the distinction through the reader, aggregates, predicates and CSV output."
summary: "Four JSON records contain two numeric samples. Follow the distinction through the reader, aggregates, predicates and CSV output."
tags: [S3 Select, SQL, JSON]
weight: 10
draft: false
url: "/blog/design/select-record-semantics/"
---

The second record omits `v`. The third sets it to `null`. A client needs both the total number of records and the average over the samples that actually have a value.

```jsonl
{"id":1,"v":10}
{"id":2}
{"id":3,"v":null}
{"id":4,"v":30}
```

| Projection over `S3Object s`   | Result    | Reason                                                  |
| ------------------------------ | --------- | ------------------------------------------------------- |
| `SELECT COUNT(*)`              | 4         | Each record supplies a row.                             |
| `SELECT COUNT(s.v)`            | 2         | Missing fields and explicit nulls contribute no sample. |
| `SELECT SUM(s.v), AVG(s.v)`    | 40 and 20 | The denominator for the average is also 2.              |
| `SELECT SUM(COALESCE(s.v, 1))` | 42        | The query supplies a default of 1 for each of two rows. |
{.wide .expand}

Check the deployed build against the linked changes and the regression cases below.

## When there is no next row {#empty}

The [reader](https://github.com/pgsty/silo/blob/4090bba10077403a3ddf124d0f16accc8f130adc/internal/s3select/select.go#L721-L743) used to reject the starting position of an empty object. It now accepts offset zero and returns EOF on the first read, avoiding a zero-length range request to the object layer. A positive offset beyond the end still fails.

The CSV reader needs to distinguish a final line without a newline from an absent line. With `FileHeaderInfo=USE`, a header alone yields zero data rows with or without a trailing newline. Empty CSV, JSON LINES and JSON DOCUMENT inputs do too. `SELECT *` emits nothing. `COUNT(*)` emits one row containing zero. See [#472](https://github.com/pgsty/silo/issues/472) and [#481](https://github.com/pgsty/silo/pull/481).

## How missing fields contribute {#missing}

An absent JSON path evaluates to `MISSING`. An explicit `null` evaluates to `NULL`. Queries can still distinguish them with the respective predicates. The [aggregate evaluator](https://github.com/pgsty/silo/blob/5a1aa7473dde76b8d136d46da5ccf95ce4502ae5/internal/s3select/sql/aggregation.go#L93) and [COALESCE](https://github.com/pgsty/silo/blob/5a1aa7473dde76b8d136d46da5ccf95ce4502ae5/internal/s3select/sql/funceval.go#L149) skip both when choosing a value. That lets `MIN` and `MAX` initialize from the first usable sample. Zero, false and the empty string remain valid values. See [#497](https://github.com/pgsty/silo/issues/497) and [#503](https://github.com/pgsty/silo/pull/503).

## Why returning false too early changes the answer {#predicates}

On this input, `WHERE NOT (s.v > 15)` should select only row 1. If the comparison returns false for an absent value, NOT also admits rows 2 and 3. The old evaluator could terminate with a comparison error after sending part of the result.

For [#498](https://github.com/pgsty/silo/issues/498), [#504](https://github.com/pgsty/silo/pull/504) carries an unknown ordering result through the boolean expression. `NOT unknown` stays unknown, `false AND unknown` is false and `true OR unknown` is true. Thus `WHERE s.v > 15 OR s.id = 2` selects rows 2 and 4. Either bound of `BETWEEN` can rule out a candidate. Otherwise an unknown bound leaves the result unknown. WHERE ultimately admits only true results.

The [ordering fix](https://github.com/pgsty/silo/blob/f13591ede046b2919f9f66fcba175146c9c5274f/internal/s3select/sql/value.go#L562-L572) leaves the existing `=`, `!=` and `IS` rules in place. With [#500](https://github.com/pgsty/silo/issues/500) fixed, `<>` uses the same comparison as `!=`. Arrays of different lengths are unequal even when the shorter one matches the start of the longer one. Check both `[1]` against `[1,2]` and the reverse order.

## Keeping an object in one CSV field {#csv}

`SELECT *` can hand a nested object to the CSV writer. The writer serialized arrays but failed on `jstream.KVS`, the representation for object members. With [#473](https://github.com/pgsty/silo/issues/473) and [#482](https://github.com/pgsty/silo/pull/482), the writer serializes the object to JSON first and lets CSV handle quoting. For `{"id":1,"owner":{"name":"ann"}}` a CSV reader sees two fields. The second contains `{"name":"ann"}`. Selecting `s.id, s.owner` explicitly gives the same result.

## Which numbers retain every digit? {#precision}

Two adjacent JSON numbers reproduce [#499](https://github.com/pgsty/silo/issues/499). For `1234567890123456789` and `1234567890123456790`, the [floating-point decoder](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/internal/s3select/jstream/decoder.go#L437-L448) can make `SELECT *` print `1234567890123457000` for both IDs. The original object bytes stay intact.

Builds with the fix preserve signed 64-bit integers through JSON input, integer literals, projection, comparisons, `IN` and `MIN`/`MAX` over integers. Filtering for either ID must select exactly one row. For CSV text, use `CAST(field AS INT)`. Reformatting output alone cannot recover digits lost before a comparison.

JSON arithmetic, decimal and exponent forms, `SUM` and `AVG` still use floating point. Dividing a JSON value of `5` by `2` gives `2.5`. The same operation on a Parquet integer gives `2`. Store larger identifiers or values with significant leading zeros as strings and compare them with string literals.

## Regression tests {#tests}

```bash
go test ./internal/s3select -run '^Test(SelectWithoutRows|SelectSkipsMissingValues|SelectComparesNullValues|SelectRejectsMismatchedComparisons|JSONNestedObjectCSVOutput|SelectNotEqualOperators|SelectInt64|SelectParquetIntegerArithmetic)$' -count=1
```
