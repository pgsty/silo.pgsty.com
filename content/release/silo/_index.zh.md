---
title: SILO Server 发布注记
linkTitle: silo
description: SILO 对象存储服务端（pgsty/silo）的版本发布日志、升级要求与交付制品记录。
weight: 10
icon: fa-solid fa-server
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
aliases:
  - /releases/silo/
  - /tags/silo/
---

**[Server 20270101](/zh/release/silo/20270101/)** 修复条件写入、批量过期与密钥轮换筛选、通知回放和 S3 Select。[下载与安装](/zh/download/)前请阅读[升级清单](/zh/release/silo/20270101/#upgrade)。跨站点按版本 ID 清理删除标记的部署请暂缓升级。

本栏目收录 **SILO Server**（[`pgsty/silo`](https://github.com/pgsty/silo)）历次正式发布说明，涵盖 `silo` 二进制、RPM/DEB/APK 系统包、`docker.io/pgsty/silo` 标准与 distroless 容器镜像、内嵌管理控制台以及独立维护的 `helm/silo` Kubernetes Chart。

标签为 `RELEASE.2027-01-01T00-00-00Z`，软件包版本为 `20270101000000.0.0`。升级前请核对[组件版本矩阵](/zh/compatibility/versions/)、[服务端升级说明](/zh/compatibility/server/)、[安全公告总表](/zh/about/security-advisories/)与[下载页](/zh/download/#server)。
