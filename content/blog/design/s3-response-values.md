---
title: "Can the next S3 request use the value it just received?"
linkTitle: "S3 responses and readback"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO Maintainers"
description: "An encrypted POST, a copied cache deadline and a sparse multipart object show how to check a response with the next request."
summary: "An encrypted POST, a copied cache deadline and a sparse multipart object show how to check a response with the next request."
tags: [S3 API, Object Metadata, Multipart Upload]
weight: 10
draft: false
url: "/blog/design/s3-response-values/"
---

A browser finishes an upload and issues a conditional GET with the returned ETag. It gets 412 even though nobody changed the object. Three parts of the POST response can carry an ETag. Only one used the value visible to the client.

Check the linked changes against the deployed build. Each decision below has a check that a second request can perform.

## One public ETag per upload {#post}

After an encrypted upload the ETag in the internal object record can differ from the one a client sees on HEAD. The [form upload handler](https://github.com/pgsty/silo/blob/a39fb49c27968596817560bf14463c8d9434d0c2/cmd/bucket-handlers.go#L1769-L1844) already computed the public value for the response header. The 201 XML and 303 redirect URL each read `objInfo.ETag` again. A header-only test misses both paths.

For [#515](https://github.com/pgsty/silo/issues/515), [#516](https://github.com/pgsty/silo/pull/516) reuses the same value in all three places. Each output handles its own quoting and encoding. Regression cases include SSE-S3, SSE-KMS, SSE-C and bucket default encryption. Keep the object and key material unchanged, and decode the XML or URL before comparison.

1. Record the POST response header and the `ETag` element in the 201 XML or the `etag` parameter in the 303 redirect.
2. Issue HEAD for the same object and compare the three values.
3. Use the value from the response body or redirect in `If-Match` on a GET. The request should succeed.

Clients should treat ETags as opaque validators. Leave the `etag` query parameter free in the redirect destination to avoid duplicate values.

## Reading an empty object conditionally {#conditions}

For [#462](https://github.com/pgsty/silo/issues/462), a corrected `GetObjectAttributes` response includes `<ObjectSize>0</ObjectSize>` when requested for an empty object. If the caller asks only for the ETag, the size element stays absent.

That ETag can be used on GET or HEAD. With the [#469](https://github.com/pgsty/silo/issues/469) fix, `If-Match` needs a strong match. A weak tag can satisfy `If-None-Match`. Repeated fields and comma-separated lists work alike. A comma inside a quoted tag belongs to that tag.

For an empty object and `Range: bytes=-1`, a failed `If-Match` returns 412 even when `If-None-Match` contains the current tag. If the first condition passes, that cache hit returns 304. Only a request still needing the last byte gets 416. An unconditional full read returns 200.

## Which date survives COPY? {#expires}

SILO parses the HTTP `Expires` header into `ObjectInfo.Expires` and removes it from the ordinary metadata map. Copying the map alone preserves `Cache-Control` but loses the date. For [#513](https://github.com/pgsty/silo/issues/513), [#514](https://github.com/pgsty/silo/pull/514) restores the source date when [selecting copy metadata](https://github.com/pgsty/silo/blob/407bcc86bdc0704a4104586ff0ca2226ac804afa/cmd/object-handlers.go#L2124-L2142).

| Request                                          | Destination `Expires` on HEAD                                                     |
| ------------------------------------------------ | --------------------------------------------------------------------------------- |
| No metadata directive, or explicit `COPY`        | Inherit the source date. An absent header stays absent.                           |
| Replace tags alone or change storage class alone | Inherit the date. The tagging directive is independent of the metadata directive. |
| `x-amz-metadata-directive: REPLACE`              | Use the supplied date. Omitting the header removes the old date.                  |
{.wide .expand}

The date controls HTTP caching. Lifecycle rules determine object expiration separately. Dates lost in past copies need to be recovered from a trusted source.

## Part numbers and positions {#parts}

Suppose an upload completes with parts 1, 3 and 7. Taking the third array entry for `partNumber=3` returns part 7. The request succeeds with the wrong bytes. For [#511](https://github.com/pgsty/silo/issues/511), [#512](https://github.com/pgsty/silo/pull/512) uses the recorded part number for both [range selection](https://github.com/pgsty/silo/blob/42e944d6352a968527e473a1e0af0ab6dc8e5257/cmd/object-api-utils.go#L686-L729) and checksum lookup.

- During upload, `ListParts` with `part-number-marker=2` should start at 3. The cursor can land in a gap. See [#460](https://github.com/pgsty/silo/issues/460) and [#455](https://github.com/pgsty/silo/pull/455).
- After completion, GET and HEAD for part 3 should return 206 with the range and length of the second segment. Check the GET body too. The absent part 2 should return 416. An unparseable part number has its own 400 response under [#518](https://github.com/pgsty/silo/pull/518).

The [multipart tests](https://github.com/pgsty/silo/blob/42e944d6352a968527e473a1e0af0ab6dc8e5257/cmd/object-handlers_test.go#L4675-L4839) use distinct payloads across plain, compressed and SSE-C paths. Identical parts of equal length can mask a wrong read.

## Resuming a ZIP listing {#zip}

List a ZIP containing `dir/a`, `dir/b` and `z.txt` with delimiter `/` and one result per page. The first page returns `dir/`. Reuse its token unchanged and the second page should contain only `z.txt`. The [#474](https://github.com/pgsty/silo/issues/474) fix skips an already returned group before checking the page limit. A common prefix must include the entire delimiter. Keeping one byte would confuse `è` and `é`, which share their first UTF-8 byte.

## Regression tests {#tests}

```bash
go test -tags kqueue,dev ./cmd -run '^Test(PostPolicyEncryptedUploadETag|APIGetObjectAttributesEmptyObjectSize|APIEmptyObjectSuffixRange|CheckPreconditionsETagList|CheckPreconditionsOrder|APICopyObjectExpires|APIGetObjectPartNumberGaps|MissingPartChecksum|ListObjectPartsSparseMarker)$' -count=1
go test -tags kqueue,dev ./cmd -run '^TestListObjectsV2InArchive(CommonPrefixPages|UTF8Delimiter)$' -count=1
```
