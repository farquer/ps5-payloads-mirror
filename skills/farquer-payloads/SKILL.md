---
name: farquer-payloads
description: >-
  维护 farquer/ps5-payloads-mirror 的 farquer 与 itsPLK 目录、ELF、图标和清单。
  在用户要求新增或更新 payload、替换 ELF、改图标、改固件、推送，或提到 farquer、itsPLK、
  payloads.json、jsDelivr 时使用。
---

# farquer payloads

在仓库根目录操作。`catalog.py` 的路径相对当前目录。

## 清单

`save_catalog` / `load_catalog` 同时维护这三份文件，不要只改其中一份：

- `farquer/payloads.json`：直链。公开字段只有 `name`、`filename`、`url`、`source`、`source_direct`、`description`、`last_update`、`version`、`category`、`checksum`、`icon_key`。
- `farquer/payloads_ghproxy.json`：每条 `url` 改用 jsDelivr。顶层 `icons_url` 由 `save_catalog` 指向同次生成的 `farquer/icon-index/` 内容快照（相对清单目录）。提交新快照并保留旧快照，以便缓存的清单继续使用对应图标。
- `farquer/meta.json`：只放 `asset_pattern`、`extract_file`、`firmware`。

三份目录的 `name` 已由用户改过。`save_catalog` 会保留已有名字，不要改写。

`url` 用 `https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/{filename}`。ghproxy 的 `url` 用 `https://cdn.jsdelivr.net/gh/farquer/ps5-payloads-mirror@main/farquer/elf/{filename}`。`source` 指向上游 releases 页，`source_direct` 是上游文件地址，这两项不要改成 jsDelivr。

## 新增或替换

1. 用户给了本地 ELF，就用那份字节，不要重新下载。只给了仓库地址时，取该仓库最新 Release 里的 ELF。
2. GitHub 用 `farquer/update_payloads.py` 的 `github_latest_from_pages`。本机没有 `gh`，`api.github.com` 容易 403。Codeberg 等 Forgejo 用 `https://{domain}/api/v1/repos/{owner}/{repo}/releases/latest`。不要发 HEAD 请求。
3. 下载只跟随 `github.com`、`release-assets.githubusercontent.com`、`objects.githubusercontent.com`。确认文件以 `\x7fELF` 开头，再算 sha256。
4. 镜像文件名是 `{name}_{version}.elf`，放进 `farquer/elf/`。被替换的旧 ELF 删掉。
5. 版本默认用 Release tag。用户说名称到某处为止、后面才是版本时，按他说的切开，不要自行加 `v`。
6. 说明写一句话中文，只根据 README 或 Release 正文，不编造功能。固件写进 `firmware`：项目写了要求就用要求；没写范围就写 `未声明`。
7. `asset_pattern` 只命中这次的 ELF，排除同 Release 的 `.zip`、`.sha256` 和其它 ELF。
8. 折腾类用 `System & Jailbreak`，其它用 `Utilities & Tools`。
9. `last_update` 用 Release 发布日期。本地 ELF 没有发布日期时用当天。保存后按 `last_update` 降序排列。
10. 清单只收 ELF。Release 里另有 XML 或压缩包、且不是这条 payload 时不要放进目录，回复里说明。

## 图标

1. 先检查上游仓库的 README、资源目录、发布资产、`icons.json` 和启动器资源。优先用上游明确用于该项目的图标或标志，保留原构图和透明度。检查源码生成的启动图标，确认它符合本流程的可辨识度要求。
2. 找不到合适的上游图标时，按项目名称和 README 记载的主要功能设计。用能看出功能的主体图形，例如移动应用用标签卡片与方向箭头，画面调校用显示器与调节滑杆。用可读的项目名或常用短名辅助识别。纯色或渐变底配首字母、缩写或项目名的排版不作为成品。
3. 输出 128×128 PNG。新绘制的方形图标用无描边圆角。在 8 倍尺寸绘制，缩小前对 RGB 做 alpha 预乘，避免透明角出现深色边。README 表格的图标使用 `width="128"` 并保留原始宽高比。检查 README 中的成品，确保主体清晰、文字可辨、边缘干净。
4. 每次换图都同步处理 `farquer/icon/` 的图片文件、README 的对应行、`farquer/icons.json`、`farquer/payloads.json` 和 `farquer/payloads_ghproxy.json`。将图标路径字符串传给 `convert_image_to_data_uri`，用 `assign_icon` 和 `save_catalog` 更新索引与清单。将索引里新图标的解码字节写入图片文件，让 README 和目录使用同一份图。核对两份清单的 `icon_key` 均能解析到这些字节。
5. 更新 README 对应行的图片 URL。使用 `https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/{filename}?v={sha256前12位}`，用实际图片字节计算版本号。定时更新也按相同规则生成链接。发布后分别检查 README 图片 URL、GitHub 原始图片以及 jsDelivr 上的清单和图标索引。确认 CDN 返回新 `icon_key` 并能解析到新图标。
6. 提交换图前逐项核对：两个清单为目标条目使用同一个 `icon_key`，`icons.json` 对应条目解码后与 `farquer/icon/` 的 PNG 逐字节一致，README 对应行指向该 PNG，版本号与图片哈希匹配，并以 128 像素宽显示。把这些关联改动一起提交。

单次换图只处理目标条目及其图片。手动更新 README 对应行，`update_readme()` 用于定时重建整张表，会按 data URI 类型导出全表图标。

## README

farquer 表格只在 `<!-- PAYLOADS_START -->` 与 `<!-- PAYLOADS_END -->` 之间改对应行。itsPLK 表格只在它自己的标记之间，链接保持 GitHub 直链。标记以外的文字不要改。itsPLK 自动更新写进表格的上游原文，即使看起来不完整，也不要顺手改写。

## 定时任务

- `update_farquer_mirror.yml` 按每条 `source` 查最新 Release，沿用已有 `name` 和 `asset_pattern`，更新版本、文件名、checksum 和 `last_update`。说明、固件和图标 key 保留。
- `source` 指向本仓库时，只会在本仓库 Release 里找匹配 ELF，不会去别的项目拉新版本。
- `update_itsPLK_mirror.yml` 仍按 itsPLK 清单增删项目、同步图标，保持 `itsPLK/payloads_ghproxy.json` 原有格式。按每项的 `source` 查原项目最新 Release，从该 Release 取版本、日期和文件，按需用 `asset_pattern` 和 `extract_file` 选择文件。校验 ELF 后计算 SHA256，更新本地镜像，再清理无引用文件。查找或下载失败时保留可用旧版，首次同步失败的项目留待下次重试。
- 两个任务都在 `git push` 成功后，刷新自己的 `payloads_ghproxy.json` 和 `icons.json`。ELF 文件名随版本变化，不刷新。直链 `payloads.json` 走 `raw.githubusercontent.com`，不经过 jsDelivr。
- 直接向 `main` 推送 farquer 的图片、`payloads_ghproxy.json` 或 `icons.json` 会触发验证和 jsDelivr 刷新。换图发布后检查该任务的结果及 CDN 实际返回内容。

## 提交

只在用户要求提交或 push 时做。提交信息是 `AI: #000000 ` 加 50 字以内的中文祈使句。不要提交 `.idea/` 和密钥。

push 前先 `git fetch`。远端超前时，把本次改动 `git stash push -u`，`git pull --ff-only`，再 `stash pop`。冲突时保留远端已经更新的其它 payload，再把本次改动重新写回。不要 force-push。
