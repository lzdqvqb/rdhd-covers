# rdhd-covers

RIDI 2026 图录的封面小图（236×340 WebP，约 13KB/张）。

- 用途：图录页���「保存本页」导出图片时，从这里同源读取封面，避免官网 CDN 的跨域限制。
- 生成：`covers.py`（批量下载 `<https://img.ridicdn.net/cover/{id}/xxlarge>` 后压缩），文件名即书号。
- 版权：所有封面版权归 RIDI Corp. 及原权利人所有，此处仅作检索定位用，随原站点下架而移除。
