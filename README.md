# PS5 Payloads 镜像源

自动镜像常用的  PlayStation 5 payload，每小时更新一次，plmgr 能一键安装和识别更新一键更新。

Fork 自 https://github.com/itsPLK/ps5-payloads-mirror. 

---

## 使用方式

可以在 payload manager 中将本仓库以多源方式添加.

### 本仓库扩展源（直连 github）

https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/payloads.json

### 本仓库扩展源（国内加速）

https://cdn.jsdelivr.net/gh/farquer/ps5-payloads-mirror@main/farquer/payloads_ghproxy.json

### itsPLK 官方源（国内加速）

https://cdn.jsdelivr.net/gh/farquer/ps5-payloads-mirror@main/itsPLK/payloads_ghproxy.json

---

## 注意

> [!CAUTION]
> **仅搬运和汇总，未经验证，需要阅读 payload 项目 readme, 风险自行承担。**
>
> **需要联网，但 y2jb 用户务必使用 nanodns 屏蔽 youtube，防止自动更新**

---

## 扩展源 Payload

<!-- PAYLOADS_START -->
| 图标 | 名称 | 版本 | 说明 | 支持固件 | 最近更新 | 源码 | 下载 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/kstuff-ng.png?v=d3c2646d7b5e" width="128" alt=""> | **kstuff-ng** | `v1.02` | 支持固件 1.00–13.60 的 kstuff，12.00–13.60 集成 FPKG。 | 1.00–13.60 | `2026-12-02` | [源码](https://github.com/EchoStretch/kstuff-ng/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/kstuff-ng_v1.02.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/VI-Patch.png?v=81b8794a5788" width="128" alt=""> | **VI-Patch** | `v1.9.1` | 给 PS5 上的 GTA VI 打补丁，默认开启 60 帧和天气修复。 | GTA VI v01.002.001 / v01.002.002（PPSA38500） | `2026-12-02` | [源码](https://github.com/ZiZc3/VI-Patch/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/VI-Patch_v1.9.1.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/GTAVI-UnlockFPS.png?v=a310940c276c" width="128" alt=""> | **GTAVI-UnlockFPS** | `v1.32` | 解除 GTA VI 的 30 帧上限，并调整内部渲染分辨率。 | 已折腾 PS5 / PS5 Pro；GTA VI v01.002.001（PPSA01547、PPSA29660、PPSA38500） | `2026-12-02` | [源码](https://github.com/HSgod/ps5-fpsunlocker-gta6/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/GTAVI-UnlockFPS_v1.32.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/LPZ-Framegen.png?v=b7ee59c445cf" width="128" alt=""> | **LPZ-Framegen** | `v1.3.1` | 在已折腾的 Base PS5 上给锁定 30 帧的游戏插入生成帧，让画面输出 60 帧。 | 已折腾 Base PS5（Fat/Slim，不支持 Pro）；13.60 开发，4.03、7.61、11.60、13.40 有测试报告；PPSA38500 v01.002.001（v01.002.002 有测试报告） | `2026-12-02` | [源码](https://github.com/Lilpez/LPZ-Framegen/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/LPZ-Framegen_v1.3.1.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/kraken-mount.png?v=2dfa8a74c199" width="128" alt=""> | **kraken-mount** | `v0.4.4` | 从内置 SSD、M.2 和 USB 挂载 PS5 游戏 | 未声明 | `2026-12-02` | [源码](https://github.com/quer3q/kraken-mount/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/kraken-mount_v0.4.4.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/kstuff-1.15-dr.png?v=51f0cb6a953e" width="128" alt=""> | **kstuff-1.15-dr** | `test6-stable` | kstuff 支持 13.6 调用 a53。 | <= 13.6 | `2026-11-30` | [源码](https://github.com/farquer/ps5-payloads-mirror) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/kstuff-1.15-dr_test6-stable.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/OmniPad-CE.png?v=56e28c211d5a" width="128" alt=""> | **OmniPad-CE** | `v1.7.2` | 让第三方手柄通过 USB、2.4 GHz 接收器或 USB 蓝牙适配器在已折腾 PS5 上模拟 DualSense，供 2 至 4 号玩家使用。 | 7.00–13.60 | `2026-11-29` | [源码](https://github.com/jpemendonca/OmniPad-CE/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/OmniPad-CE_v1.7.2.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/PS5-Cleanup.jpg?v=78e5c2e09912" width="128" alt=""> | **PS5-Cleanup** | `v1.4` | 清理已折腾 PS5 上的残留数据，无需重装系统或恢复出厂。 | 10.60–13.60（已测试，含 Slim 和 Pro） | `2026-11-28` | [源码](https://github.com/xXBneutzerNameXx/PS5-Cleanup/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/PS5-Cleanup_v1.4.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/ZhiThemes.png?v=e553edfa57d4" width="128" alt=""> | **ZhiThemes** | `v0.1.1-alpha` | 为 PS5 主界面自定义主题、壁纸、游戏封面和文件夹，支持网页编辑。 | 4.03、6.02、7.00、9.00–13.60 | `2026-11-23` | [源码](https://github.com/itsRealZhi/ZhiThemes/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/ZhiThemes_v0.1.1-alpha.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/TITAN-CORE.jpg?v=e70a698104ce" width="128" alt=""> | **TITAN-CORE** | `v1.0.0` | 带原生 FPKG 引擎、外置硬盘安装和实时诊断的 PS5 游戏工作区。 | 未声明 | `2026-11-16` | [源码](https://github.com/devchmod/TITAN-CORE/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/TITAN-CORE_v1.0.0.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/PS5-TabShifter.png?v=e5fa4560d1ab" width="128" alt=""> | **PS5-TabShifter** | `v1.4.0` | 在游戏和媒体标签之间移动应用，并可隐藏或固定主界面图标。 | 5.00–13.60 | `2026-11-13` | [源码](https://github.com/xvvulcanvx/PS5-TabShifter/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/PS5-TabShifter_v1.4.0.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/PlayTime.png?v=35b36d07ee97" width="128" alt=""> | **PlayTime** | `v1.0.0` | 在网页上查看并修改已安装游戏的游玩时长。 | 随 loader 支持的全部固件 | `2026-10-23` | [源码](https://github.com/ghost1372/PlayTime/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/PlayTime_v1.0.0.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/ps5-account-activator.png?v=9ffef5c2755d" width="128" alt=""> | **ps5-account-activator** | `v2.1.0` | 一次完成当前用户的离线账号激活和 NP 假登录。 | 未声明 | `2026-10-17` | [源码](https://github.com/Epinorr/ps5-account-activator/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/ps5-account-activator_v2.1.0.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/any-pad.png?v=5cefdad185dd" width="128" alt=""> | **any-pad** | `v0.9.5-beta` | 通过主机自带蓝牙，把其他平台手柄当作虚拟 DualSense 在已折腾 PS5 上使用。 | 10.01 已测试 | `2026-10-14` | [源码](https://codeberg.org/elmonomalva0/Any-Pad-ps5/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/any-pad_v0.9.5-beta.elf) |
| <img src="https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/icon/ps5-account-tools.png?v=68645971eead" width="128" alt=""> | **ps5-account-tools** | `v1.2` | 在 6769 端口提供网页，用来管理本地账号、离线激活、假登录并更换头像。 | 未声明 | `2026-09-19` | [源码](https://github.com/MangoScango/ps5-account-tools/releases) | [下载](https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/farquer/elf/ps5-account-tools_v1.2.elf) |
<!-- PAYLOADS_END -->

---

## itsPLK 国内加速

基于 https://github.com/itsPLK/ps5-payloads-mirror/blob/main/payloads_v2.json

<!-- ITSPLK_START -->
| 图标 | 名称 | 版本 | 说明 | 支持固件 | 最近更新 | 源码 | 下载 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| <img src="itsPLK/icon/ps5upload.png" width="128" alt=""> | **ps5upload** | `v13.0.20` | 把游戏、应用和自制程序传到已折腾 PS5，断线后可以续传。 | 1.00–14.10（5.10、9.60、13.60 已测试） | `2026-12-02` | [源码](https://github.com/phantomptr/ps5upload/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5upload_v13.0.20.elf) |
| <img src="itsPLK/icon/kstuff-ng.png" width="128" alt=""> | **kstuff-ng** | `v1.02` | Next-generation kstuff with FPKG support (FW 1.00-13.60) | 未声明 | `2026-12-02` | [源码](https://github.com/EchoStretch/kstuff-ng/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/kstuff-ng_v1.02.elf) |
| <img src="itsPLK/icon/Disk_Space_Analyzer.png" width="128" alt=""> | **Disk Space Analyzer** | `v1.5.0` | Running out of space on your PS5? Find out where it went. | 未声明 | `2026-12-02` | [源码](https://github.com/igorwojda/ps5-disk-space-analyzer/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-disk-space-analyzer_v1.5.0.elf) |
| <img src="itsPLK/icon/pldmgr.png" width="128" alt=""> | **pldmgr** | `v0.6.5` | 用网页管理、导入并自动加载 PS5 payload。 | 未声明 | `2026-11-30` | [源码](https://github.com/itsPLK/pldmgr/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/pldmgr_v0.6.5.elf) |
| <img src="itsPLK/icon/ps5-dump-forge.png" width="128" alt=""> | **ps5-dump-forge** | `v0.6.1` | 在 PS5、Windows、macOS 和 Linux 上转换并编辑游戏转储和多种封装格式。 | 未声明 | `2026-11-29` | [源码](https://github.com/quer3q/ps5-dump-forge/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-dump-forge_v0.6.1.elf) |
| <img src="itsPLK/icon/PS5Save.png" width="128" alt=""> | **PS5Save** | `v4` | 用 USB 自动备份已折腾 PS5 的游戏存档和文件。 | 未声明 | `2026-11-29` | [源码](https://github.com/heni0xyz/PS5Save/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/PS5Save_v4.elf) |
| <img src="itsPLK/icon/ps5debug-NG.jpg" width="128" alt=""> | **ps5debug-NG** | `1.3.3` | 运行在已折腾 PS5 用户态里的调试 payload。 | 3.00–13.60（列出的点版本已完全验证） | `2026-11-29` | [源码](https://github.com/Pharaoh2k/ps5debug-NG/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5debug-NG_1.3.3.elf) |
| <img src="itsPLK/icon/zftpd.png" width="128" alt=""> | **zftpd** | `v1.7.1` | 零拷贝 FTP 服务，同时提供主机 payload。 | 未声明 | `2026-11-27` | [源码](https://github.com/seregonwar/zftpd/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/zftpd_v1.7.1.elf) |
| <img src="itsPLK/icon/ps5-web-file-manager.png" width="128" alt=""> | **ps5-web-file-manager** | `v1.15` | 带网页界面的 PS5 文件管理器，用来把游戏转储从 USB 拷到内置存储。 | 未声明 | `2026-11-26` | [源码](https://github.com/owendswang/ps5-web-file-manager/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-web-file-manager_v1.15.elf) |
| <img src="itsPLK/icon/PrefBar.jpg" width="128" alt=""> | **PrefBar** | `v0.3.1` | ( Active Development: PrefBar ships almost weekly on weekends. | 未声明 | `2026-11-24` | [源码](https://github.com/X1NONs/PrefBar/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/PrefBar_v0.3.1.elf) |
| <img src="itsPLK/icon/WebKit-Autoloader-Installer.svg" width="128" alt=""> | **WebKit-Autoloader-Installer** | `v0.8.4` | 自动加载 WebKit 漏洞和 ELF payload。 | 3.00–13.60 | `2026-11-23` | [源码](https://github.com/itsPLK/ps5-webkit-autoloader/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/WebKit-Autoloader-Installer_v0.8.4.elf) |
| <img src="itsPLK/icon/garlic-savemgr.png" width="128" alt=""> | **garlic-savemgr** | `v2.0` | 在已折腾 PS5 上解密、加密和浏览存档，自带网页界面。 | 未声明 | `2026-11-20` | [源码](https://git.etawen.dev/earthonion/garlic-savemgr/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/garlic-savemgr_v2.0.elf) |
| <img src="itsPLK/icon/elfldr.png" width="128" alt=""> | **elfldr** | `v0.28` | 给已折腾 PS5 用的 ELF 加载器，加载后在后台持续运行。 | 未声明 | `2026-11-19` | [源码](https://github.com/ps5-payload-dev/elfldr/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/elfldr_v0.28.elf) |
| <img src="itsPLK/icon/NeoEnabler.png" width="128" alt=""> | **NeoEnabler** | `0.7.0` | 让 PS4 游戏在 PS5 上以 PS4 Pro 模式和更高分辨率运行。 | 4.00–13.60（13.20、13.60 已测试） | `2026-11-16` | [源码](https://github.com/gasb07/NeoEnabler/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/NeoEnabler_0.7.0.elf) |
| <img src="itsPLK/icon/orbit-play-ps5.png" width="128" alt=""> | **orbit-play-ps5** | `v0.8.1` | Remote Play for your jailbroken PS5. | 未声明 | `2026-11-14` | [源码](https://github.com/saawant12/orbit-play-ps5/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/orbit-play-ps5_v0.8.1.elf) |
| <img src="itsPLK/icon/ps4mount.png" width="128" alt=""> | **ps4mount** | `v0.8.0` | 不安装到主机，直接从 USB 在已折腾 PS5 上运行 PS4 假 PKG。 | 5.50+（6.00 起常规注册，13.20 已测试） | `2026-11-13` | [源码](https://github.com/gasb07/ps4mount/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps4mount_v0.8.0.elf) |
| <img src="itsPLK/icon/LiveShell.png" width="128" alt=""> | **LiveShell** | `v1.7.0` | 给 PS5 主界面使用可下载的动画壁纸。 | 未声明 | `2026-11-10` | [源码](https://github.com/ZiZc3/LiveShell/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/LiveShell_v1.7.0.elf) |
| <img src="itsPLK/icon/ps5-web-browser-fullscreen.png" width="128" alt=""> | **ps5-web-browser-fullscreen** | `v0.1b` | Make the PS5 web browser fullscreen (1920x1080) while keeping the analog-stick pointer, X click, circle back and localhost access. | 未声明 | `2026-11-10` | [源码](https://github.com/owendswang/ps5-web-browser-fullscreen/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-web-browser-fullscreen_v0.1b.elf) |
| <img src="itsPLK/icon/ftpsrv.jpg" width="128" alt=""> | **ftpsrv** | `v0.22` | 在已折腾 PS4 或 PS5 上运行的 FTP 服务器，端口 2121。 | 未声明 | `2026-11-08` | [源码](https://github.com/ps5-payload-dev/ftpsrv/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ftpsrv_v0.22.elf) |
| <img src="itsPLK/icon/ShadowMountPlus.png" width="128" alt=""> | **ShadowMountPlus** | `1.7beta12` | 在已折腾 PS5 后台自动挂载镜像。 | 全部已折腾固件（需 kstuff-lite v1.07+） | `2026-11-08` | [源码](https://github.com/drakmor/ShadowMountPlus/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ShadowMountPlus_1.7beta12.elf) |
| <img src="itsPLK/icon/CheatRunner.jpg" width="128" alt=""> | **CheatRunner** | `v0.18.1` | 在已折腾 PS5 上通过网页使用的金手指训练器。 | 未声明 | `2026-11-03` | [源码](https://github.com/notmaj0r/CheatRunner/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/CheatRunner_v0.18.1.elf) |
| <img src="itsPLK/icon/ps5-smbd.jpg" width="128" alt=""> | **ps5-smbd** | `v0.3.0` | The PS5's /data and /mnt as Windows shares, from a payload: \\ \data and \\ \mnt , | 未声明 | `2026-10-31` | [源码](https://github.com/Marice/ps5-smbd/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-smbd_v0.3.0.elf) |
| <img src="itsPLK/icon/WelcomeHubActivator.jpg" width="128" alt=""> | **WelcomeHubActivator** | `v1.2.0` | 在 PS5 上启用 Welcome Hub。 | 10.00–13.60 | `2026-10-23` | [源码](https://github.com/ghost1372/WelcomeHubActivator/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/WelcomeHubActivator_v1.2.0.elf) |
| <img src="itsPLK/icon/ps5-homeassistant.jpg" width="128" alt=""> | **ps5-homeassistant** | `v0.3.0` | Your jailbroken PS5 as a device in Home Assistant, from inside the console. | 未声明 | `2026-10-23` | [源码](https://github.com/Marice/ps5-homeassistant/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-homeassistant_v0.3.0.elf) |
| <img src="itsPLK/icon/ps5-exporter.jpg" width="128" alt=""> | **ps5-exporter** | `v0.3.1` | 给已折腾 PS5 用的 Prometheus 导出器。 | 13.60 已验证 | `2026-10-19` | [源码](https://github.com/Marice/ps5-exporter/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-exporter_v0.3.1.elf) |
| <img src="itsPLK/icon/onionHEN.png" width="128" alt=""> | **onionHEN** | `v0.9.0` | 面向 PS5 的一体化 HEN 和工具箱。 | 未声明 | `2026-10-15` | [源码](https://github.com/aydencharles/onionHEN/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/onionHEN_v0.9.0.elf) |
| <img src="itsPLK/icon/ps-patch-system.jpg" width="128" alt=""> | **ps-patch-system** | `38108724867` | 应用补丁系统。 | 未声明 | `2026-10-11` | [源码](https://github.com/illusionyy/ps-patch-system/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps-patch-system_38108724867.elf) |
| <img src="itsPLK/icon/PKG-Manager.png" width="128" alt=""> | **PKG-Manager** | `v1.5.1` | 在 PS5 上浏览并安装 USB、光盘或 SMB 共享中的 PKG。 | 未声明 | `2026-10-10` | [源码](https://github.com/itsPLK/ps5-pkg-manager/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/PKG-Manager_v1.5.1.elf) |
| <img src="itsPLK/icon/ps5-app-dumper.png" width="128" alt=""> | **ps5-app-dumper** | `v2.10` | 把 PS5 应用文件从 pfsmnt 导出到已连接的 USB 存储。 | 1.00–13.60 | `2026-10-03` | [源码](https://github.com/EchoStretch/ps5-app-dumper/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-app-dumper_v2.10.elf) |
| <img src="itsPLK/icon/kstuff-lite.png" width="128" alt=""> | **kstuff-lite** | `v1.11` | kstuff 的精简版。 | 未声明 | `2026-09-20` | [源码](https://github.com/EchoStretch/kstuff-lite/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/kstuff-lite_v1.11.elf) |
| <img src="itsPLK/icon/ftpsrv-drakmor.png" width="128" alt=""> | **ftpsrv-drakmor** | `1.16-ng-stable` | drakmor 维护的 ftpsrv，在已折腾 PS4 或 PS5 上提供 FTP。 | 未声明 | `2026-09-20` | [源码](https://github.com/drakmor/ftpsrv/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ftpsrv-drakmor_1.16-ng-stable.elf) |
| <img src="itsPLK/icon/ps5-linux-loader.jpg" width="128" alt=""> | **ps5-linux-loader** | `v2.5` | 利用 HV 漏洞，在 PS5 Phat、Slim 和 Pro 上启动 Linux。 | Phat/Slim 3.00–7.61、11.00–13.60；Pro 11.00–13.60 | `2026-09-05` | [源码](https://github.com/ps5-linux/ps5-linux-loader/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-linux-loader_v2.5.elf) |
| <img src="itsPLK/icon/ps5-date-time-sync.png" width="128" alt=""> | **ps5-date-time-sync** | `v1.0.0` | 用公共 NTP 服务器恢复 PS5 的系统日期和时间。 | 未声明 | `2026-08-24` | [源码](https://github.com/kerrdec97/ps5-date-time-sync/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/ps5-date-time-sync_v1.0.0.elf) |
| <img src="itsPLK/icon/BFpilot.jpg" width="128" alt=""> | **BFpilot** | `v0.4.4` | 在 PS5 上通过浏览器使用的轻量文件管理器。 | 11.60 已测试 | `2026-08-11` | [源码](https://github.com/ItsBlurf/BFpilot/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/BFpilot_v0.4.4.elf) |
| <img src="itsPLK/icon/nanoDNS.png" width="128" alt=""> | **nanoDNS** | `0.4` | 在 PS4 或 PS5 上运行的本地 DNS 代理。 | 未声明 | `2026-08-04` | [源码](https://github.com/drakmor/nanoDNS/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/nanoDNS_0.4.elf) |
| <img src="itsPLK/icon/websrv.png" width="128" alt=""> | **websrv** | `v0.34` | 在已折腾 PS5 上运行的简易网页服务器，端口 8080。 | 未声明 | `2026-08-02` | [源码](https://github.com/ps5-payload-dev/websrv/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/websrv_v0.34.elf) |
| <img src="itsPLK/icon/shsrv.png" width="128" alt=""> | **shsrv** | `v0.20` | 在已折腾 PS5 上提供类 telnet 的简易 shell，端口 2323。 | 未声明 | `2026-08-02` | [源码](https://github.com/ps5-payload-dev/shsrv/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/shsrv_v0.20.elf) |
| <img src="itsPLK/icon/klogsrv.png" width="128" alt=""> | **klogsrv** | `v0.9` | 把已折腾主机的 /dev/klog 转发到端口 3232。 | 未声明 | `2026-08-02` | [源码](https://github.com/ps5-payload-dev/klogsrv/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/klogsrv_v0.9.elf) |
|  | **Lapy-JB-Daemon** | `v1.2` | 模仿 etaHEN 按需折腾接口的独立守护进程。 | 未声明 | `2026-06-01` | [源码](https://github.com/itsPLK/PS5-Lapy-JB-Daemon/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/Lapy-JB-Daemon_v1.2.elf) |
| <img src="itsPLK/icon/BackPork.jpg" width="128" alt=""> | **BackPork** | `0.1` | 游戏启动时自动挂载系统库，用来旁加载。 | 未声明 | `2026-04-30` | [源码](https://github.com/BestPig/BackPork/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/BackPork_0.1.elf) |
| <img src="itsPLK/icon/etaHEN.jpg" width="128" alt=""> | **etaHEN** | `2.5B` | 一体化的 PS5 Homebrew Enabler。 | 未声明 | `2025-12-25` | [源码](https://github.com/etaHEN/etaHEN/releases) | [下载](https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/etaHEN_2.5B.bin) |
<!-- ITSPLK_END -->
