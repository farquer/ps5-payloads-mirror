"""Use itsPLK for catalog membership and project releases for the binaries."""
import base64
import hashlib
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from http.client import HTTPException
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if ROOT.name in ("farquer", "itsPLK"):
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
from catalog import atomic_json, catalog_name, proxy_catalog
from farquer.update_payloads import get_latest_release, github_latest_from_pages

UPSTREAM_V2 = "https://raw.githubusercontent.com/itsPLK/ps5-payloads-mirror/main/payloads_v2.json"
UPSTREAM_ICONS = "https://raw.githubusercontent.com/itsPLK/ps5-payloads-mirror/main/icons.json"
ALLOWED_URLS = {UPSTREAM_V2, UPSTREAM_ICONS}
OUTPUT = ROOT / "itsPLK" / "payloads_ghproxy.json"
ICONS_JSON = ROOT / "itsPLK" / "icons.json"
ICON_DIR = ROOT / "itsPLK" / "icon"
ELF_DIR = ROOT / "itsPLK" / "elf"
README = ROOT / "README.md"
_slug = os.environ.get("GITHUB_REPOSITORY", "farquer/ps5-payloads-mirror")
MIRROR_OWNER, MIRROR_REPO = _slug.split("/", 1)
ELF_RAW = f"https://raw.githubusercontent.com/{MIRROR_OWNER}/{MIRROR_REPO}/main/itsPLK/elf"
ASSET_HOSTS = {"github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"}
MAX_ELF = 95_000_000
MAX_BYTES = 8_000_000
START = "<!-- ITSPLK_START -->"
END = "<!-- ITSPLK_END -->"
HEADING = "## itsPLK 国内加速"
SOURCE_LINE = "基于 https://github.com/itsPLK/ps5-payloads-mirror/blob/main/payloads_v2.json"
README_BRANCHES = ("main", "master")
README_NAMES = ("README.md", "readme.md", "README.MD", "Readme.md")
README_URL = re.compile(
    r"https://raw\.githubusercontent\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/(?:main|master)/(?:README\.md|readme\.md|README\.MD|Readme\.md)"
)
# 各项目 README 首页的一句话说明。定时任务仍会重新读取 README 来更新固件。
HOMEPAGE_SUMMARY = {
    "ps5upload": "把游戏、应用和自制程序传到已折腾 PS5，断线后可以续传。",
    "ps5-dump-forge": "在 PS5、Windows、macOS 和 Linux 上转换并编辑游戏转储和多种封装格式。",
    "NeoEnabler": "让 PS4 游戏在 PS5 上以 PS4 Pro 模式和更高分辨率运行。",
    "PS5Save": "用 USB 自动备份已折腾 PS5 的游戏存档和文件。",
    "ps4mount": "不安装到主机，直接从 USB 在已折腾 PS5 上运行 PS4 假 PKG。",
    "garlic-savemgr": "在已折腾 PS5 上解密、加密和浏览存档，自带网页界面。",
    "ps5-web-file-manager": "带网页界面的 PS5 文件管理器，用来把游戏转储从 USB 拷到内置存储。",
    "LiveShell": "给 PS5 主界面使用可下载的动画壁纸。",
    "WebKit-Autoloader-Installer": "自动加载 WebKit 漏洞和 ELF payload。",
    "ftpsrv": "在已折腾 PS4 或 PS5 上运行的 FTP 服务器，端口 2121。",
    "ShadowMountPlus": "在已折腾 PS5 后台自动挂载镜像。",
    "CheatRunner": "在已折腾 PS5 上通过网页使用的金手指训练器。",
    "zftpd": "零拷贝 FTP 服务，同时提供主机 payload。",
    "WelcomeHubActivator": "在 PS5 上启用 Welcome Hub。",
    "elfldr": "给已折腾 PS5 用的 ELF 加载器，加载后在后台持续运行。",
    "pldmgr": "用网页管理、导入并自动加载 PS5 payload。",
    "ps5-exporter": "给已折腾 PS5 用的 Prometheus 导出器。",
    "onionHEN": "面向 PS5 的一体化 HEN 和工具箱。",
    "ps-patch-system": "应用补丁系统。",
    "PKG-Manager": "在 PS5 上浏览并安装 USB、光盘或 SMB 共享中的 PKG。",
    "ps5-app-dumper": "把 PS5 应用文件从 pfsmnt 导出到已连接的 USB 存储。",
    "ps5debug-NG": "运行在已折腾 PS5 用户态里的调试 payload。",
    "kstuff-lite": "kstuff 的精简版。",
    "ftpsrv-drakmor": "drakmor 维护的 ftpsrv，在已折腾 PS4 或 PS5 上提供 FTP。",
    "ps5-linux-loader": "利用 HV 漏洞，在 PS5 Phat、Slim 和 Pro 上启动 Linux。",
    "ps5-date-time-sync": "用公共 NTP 服务器恢复 PS5 的系统日期和时间。",
    "BFpilot": "在 PS5 上通过浏览器使用的轻量文件管理器。",
    "nanoDNS": "在 PS4 或 PS5 上运行的本地 DNS 代理。",
    "websrv": "在已折腾 PS5 上运行的简易网页服务器，端口 8080。",
    "shsrv": "在已折腾 PS5 上提供类 telnet 的简易 shell，端口 2323。",
    "klogsrv": "把已折腾主机的 /dev/klog 转发到端口 3232。",
    "Lapy-JB-Daemon": "模仿 etaHEN 按需折腾接口的独立守护进程。",
    "BackPork": "游戏启动时自动挂载系统库，用来旁加载。",
    "etaHEN": "一体化的 PS5 Homebrew Enabler。",
}


class RejectRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_json(url):
    if url not in ALLOWED_URLS:
        raise ValueError("Unexpected upstream URL")
    opener = urllib.request.build_opener(RejectRedirect)
    request = urllib.request.Request(url, headers={"User-Agent": "ps5-payloads-mirror"})
    with opener.open(request, timeout=30) as response:
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Upstream response is too large")
    return json.loads(payload.decode("utf-8"))


def parse_icon(data):
    if not isinstance(data, str) or "," not in data:
        return None
    header, encoded = data.split(",", 1)
    if not header.startswith("data:image/") or ";base64" not in header:
        return None
    kind = header.split("/")[-1].split(";")[0]
    ext = {"png": "png", "jpeg": "jpg", "svg+xml": "svg"}.get(kind)
    if not ext:
        return None
    try:
        raw = base64.b64decode(encoded, validate=True)
    except Exception:
        return None
    if not raw or len(raw) > 65536:
        return None
    return ext, raw


def cell(value, fallback):
    text = fallback if value is None or value == "" else str(value)
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def direct_url(url):
    prefix = "https://gh-proxy.farquer.eu.org/"
    if isinstance(url, str) and url.startswith(prefix):
        return url[len(prefix):]
    return url


def github_repo(source):
    if not isinstance(source, str):
        return None
    if source.startswith("https://cdn.jsdelivr.net/gh/"):
        return None
    match = re.match(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)(?:/|$)", source)
    if not match or any(part in (".", "..") for part in match.groups()):
        return None
    return match.group(1), match.group(2)


def fetch_text(url):
    if not README_URL.fullmatch(url):
        raise ValueError("Unexpected README URL")
    opener = urllib.request.build_opener(RejectRedirect)
    request = urllib.request.Request(url, headers={"User-Agent": "ps5-payloads-mirror"})
    with opener.open(request, timeout=20) as response:
        payload = response.read(500_001)
    if len(payload) > 500_000:
        raise ValueError("README is too large")
    return payload.decode("utf-8", "replace")


def fetch_readme(owner, repo):
    for branch in README_BRANCHES:
        for name in README_NAMES:
            url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{name}"
            try:
                return fetch_text(url)
            except Exception:
                continue
    return ""


def clean_inline(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("&ndash;", "-").replace("&mdash;", "-")
    text = re.sub(r"[*_`>#]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def version_key(value):
    parts = [int(part) for part in value.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def compress_versions(values):
    items = sorted(set(values), key=version_key)
    if not items:
        return ""
    ranges = []
    start = previous = items[0]
    for value in items[1:]:
        if version_key(value)[0] - version_key(previous)[0] > 1:
            ranges.append((start, previous))
            start = value
        previous = value
    ranges.append((start, previous))
    return "、".join(start if start == end else f"{start}–{end}" for start, end in ranges)


def versions_between(text, start, end):
    begin = text.find(start)
    if begin < 0:
        return []
    finish = text.find(end, begin + len(start))
    chunk = text[begin:finish if finish > begin else None]
    return re.findall(r"\*\*(\d+\.\d+(?:\.\d+)?)\*\*", chunk)


def firmware_from_readme(text):
    badge = re.search(
        r"PS5_firmware-(\d+\.\d+)_–_(\d+\.\d+)_supported(?:_[^\"']*?_([0-9._,&]+)_tested)?",
        text,
    )
    if badge:
        tested = "、".join(re.findall(r"\d+\.\d+", (badge.group(3) or "").replace("_", " ")))
        span = f"{badge.group(1)}–{badge.group(2)}"
        return f"{span}（{tested} 已测试）" if tested else span
    if "**PS5 Phat and Slim:**" in text and "**PS5 Pro:**" in text:
        phat = compress_versions(versions_between(text, "**PS5 Phat and Slim:**", "**PS5 Pro:**"))
        pro = compress_versions(versions_between(text, "**PS5 Pro:**", "Support for 1.xx"))
        if phat or pro:
            return f"Phat/Slim {phat}；Pro {pro}"
    plain = clean_inline(text)
    matched = re.search(r"Supports all Jailbroken PS5 firmwares running.*?[Kk]stuff-lite v([0-9.]+)\+", plain)
    if matched:
        return f"全部已折腾固件（需 kstuff-lite v{matched.group(1)}+）"
    matched = re.search(r"[Ss]upports firmwares?\s+(\d+\.\d+)\s*-\s*(\d+\.\d+)", plain)
    if matched:
        return f"{matched.group(1)}–{matched.group(2)}"
    matched = re.search(r"[Jj]ailbroken\s+(\d+\.\d+)\s*-\s*(\d+\.\d+)", plain)
    if matched:
        return f"{matched.group(1)}–{matched.group(2)}"
    matched = re.search(r"on firmware\s+(\d+\.\d+)\s+to\s+(\d+\.\d+)\s*\(tested on ([^)]+)\)", plain, re.I)
    if matched:
        tested = "、".join(re.findall(r"\d+\.\d+", matched.group(3)))
        span = f"{matched.group(1)}–{matched.group(2)}"
        return f"{span}（{tested} 已测试）" if tested else span
    matched = re.search(r"firmware\s+(\d+\.\d+)\s*[–-]\s*(\d+\.\d+)", plain, re.I)
    if matched:
        return f"{matched.group(1)}–{matched.group(2)}"
    if "Any firmware with fake PKG support" in text and "tested on 13.20" in text:
        return "5.50+（6.00 起常规注册，13.20 已测试）"
    if "Fully Verified" in text and "## Supported firmwares" in text:
        section = text[text.find("## Supported firmwares"):text.find("## Supported firmwares") + 2500]
        span = compress_versions(re.findall(r"\d+\.\d+(?:\.\d+)?", section))
        if span:
            return f"{span}（列出的点版本已完全验证）"
    matched = re.search(r"[Tt]ested on firmware\s+(\d+\.\d+)", plain)
    if matched:
        return f"{matched.group(1)} 已测试"
    matched = re.search(r"[Vv]erified on .{0,120}?firmware\s+(\d+\.\d+)", plain)
    if matched:
        return f"{matched.group(1)} 已验证"
    return "未声明"


def description_from_readme(text, fallback):
    stripped = re.sub(r"```.*?```", " ", text, flags=re.S)
    chunks = []
    for line in stripped.splitlines():
        raw = line.strip()
        if not raw or raw.startswith(("##", "#", "|", "---", "<!--", "- ", "* ", "!")):
            continue
        sentence = clean_inline(raw)
        if len(sentence) < 30 or re.search(r"https?://|Discord|Repository:|buy me a coffee|work in progress", sentence, re.I):
            continue
        chunks.append(sentence)
        if sum(len(item) for item in chunks) > 80:
            break
    blob = " ".join(chunks)
    matched = re.search(r".{30,200}?[.。]", blob)
    sentence = (matched.group(0) if matched else blob[:180]).strip(" -")
    if len(sentence) < 30 or sentence[:1].islower() or "[" in sentence:
        return fallback or "未提供说明"
    return sentence


def with_project_page(item, readme_text):
    updated = dict(item)
    summary = HOMEPAGE_SUMMARY.get(item.get("name"))
    if summary:
        updated["description"] = summary
    elif readme_text:
        updated["description"] = description_from_readme(readme_text, item.get("description"))
    updated["firmware"] = firmware_from_readme(readme_text) if readme_text else (item.get("firmware") or "未声明")
    return updated


def icon_markup(item, icons):
    parsed = parse_icon(icons.get(item.get("icon_key")) if isinstance(icons, dict) else None)
    if not parsed:
        return "", None
    ext, raw = parsed
    filename = re.sub(r"[^A-Za-z0-9._-]", "_", item.get("name") or "icon") + "." + ext
    return f'<img src="itsPLK/icon/{filename}" width="128" alt="">', (filename, raw)


def render_table(payloads, icons):
    rows = [
        "| 图标 | 名称 | 版本 | 说明 | 支持固件 | 最近更新 | 源码 | 下载 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    files = {}
    for item in payloads:
        markup, icon_file = icon_markup(item, icons)
        if icon_file:
            files[icon_file[0]] = icon_file[1]
        source = direct_url(item.get("source")) or "#"
        url = direct_url(item.get("url")) or "#"
        rows.append(
            "| {icon} | **{name}** | `{version}` | {description} | {firmware} | `{updated}` | [源码]({source}) | [下载]({url}) |".format(
                icon=markup,
                name=cell(item.get("name"), "Unknown"),
                version=cell(item.get("version"), "Unknown"),
                description=cell(item.get("description"), "未提供说明"),
                firmware=cell(item.get("firmware"), "未声明"),
                updated=cell(item.get("last_update"), "Unknown"),
                source=cell(source, "#"),
                url=cell(url, "#"),
            )
        )
    return "\n".join(rows), files


def update_readme_text(content, table):
    block = f"{START}\n{table}\n{END}"
    if START in content and END in content:
        pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
        return pattern.sub(block, content, count=1)
    section = f"{HEADING}\n\n{SOURCE_LINE}\n\n{block}\n"
    lines = content.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.strip() == "### itsPLK 官方源":
            newline = "\n" if line.endswith("\n") else ""
            lines[index] = section.rstrip() + newline
            return "".join(lines)
    if "<!-- PAYLOADS_END -->" in content:
        return content.replace("<!-- PAYLOADS_END -->", "<!-- PAYLOADS_END -->\n\n---\n\n" + section, 1)
    return content.rstrip() + "\n\n" + section


def write_icons(files):
    ICON_DIR.mkdir(exist_ok=True)
    for name, raw in files.items():
        (ICON_DIR / name).write_bytes(raw)
    for path in ICON_DIR.iterdir():
        if path.is_file() and path.name not in files:
            path.unlink()


class AssetRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname not in ASSET_HOSTS or parsed.username:
            return None
        return urllib.request.Request(newurl, headers={"User-Agent": "ps5-payloads-mirror"})


def load_payloads(path):
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    payloads = data.get("payloads", []) if isinstance(data, dict) else []
    return payloads if isinstance(payloads, list) else []


def sync_catalog(previous, current, elf_dir):
    """Match ghproxy to the current catalog and drop ELF files it no longer names.

    A failed lookup or download leaves a name-only entry. Keep its last
    installed release if possible; never publish an unavailable new item.
    """
    previous_by_name = {}
    for item in previous:
        name = item.get("name")
        if isinstance(name, str) and name:
            previous_by_name[name] = item
    synced = []
    for item in current:
        filename = item.get("filename")
        if filename and (elf_dir / filename).is_file():
            synced.append(item)
            continue
        old = previous_by_name.get(item.get("name"))
        old_filename = old.get("filename") if isinstance(old, dict) else None
        if old_filename and (elf_dir / old_filename).is_file():
            print(f"  Keep {old_filename}")
            synced.append(old)
    keep = {item.get("filename") for item in synced if item.get("filename")}
    if elf_dir.exists():
        for path in elf_dir.iterdir():
            if path.is_file() and path.name not in keep:
                print(f"  Remove old file {path.name}")
                path.unlink()
    return synced


def project_release(owner, repo):
    # GitHub Actions supplies a token for gh. The page lookup also handles
    # repositories with only pre-releases and local runs without gh.
    if os.environ.get("GITHUB_TOKEN"):
        release = get_latest_release("github.com", owner, repo)
        if release:
            return release
    return github_latest_from_pages(owner, repo)


def select_asset(item, release):
    pattern = item.get("asset_pattern")
    extensions = (".zip",) if item.get("extract_file") else (".elf", ".bin")
    candidates = [
        asset for asset in release["assets"]
        if asset["name"].lower().endswith(extensions)
        and (not pattern or re.search(pattern, asset["name"], re.I))
    ]
    if len(candidates) > 1:
        for hint in ("ps5", item["name"].lower(), ".elf"):
            matching = [a for a in candidates if hint in a["name"].lower()]
            if matching:
                candidates = matching
        exact = [a for a in candidates if Path(a["name"]).stem.lower() == item["name"].lower()]
        if exact:
            candidates = exact
    if len(candidates) != 1:
        raise ValueError(f"expected one release asset, found {len(candidates)}")
    return candidates[0]


def project_asset_url(repo, release, asset):
    # GitHub can return a renamed repository's canonical release page.
    canonical = github_repo(release.get("html_url")) or repo
    if "/".join(canonical).lower() == "itsplk/ps5-payloads-mirror":
        raise ValueError("unexpected mirror release")
    url = asset["browser_download_url"]
    parsed = urllib.parse.urlsplit(url)
    prefix = f"/{canonical[0]}/{canonical[1]}/releases/download/"
    path = urllib.parse.unquote(parsed.path)
    if (parsed.scheme != "https" or parsed.netloc != "github.com" or parsed.query or parsed.fragment
            or "/" in asset["name"] or path[:len(prefix)].lower() != prefix.lower()
            or path[len(prefix):] != f"{release['tag_name']}/{asset['name']}"):
        raise ValueError("asset does not belong to the project release")
    return url


def fetch_asset(url):
    opener = urllib.request.build_opener(AssetRedirect)
    request = urllib.request.Request(url, headers={"User-Agent": "ps5-payloads-mirror"})
    with opener.open(request, timeout=60) as response:
        data = response.read(MAX_ELF + 1)
    if len(data) > MAX_ELF:
        raise ValueError("release asset larger than 95 MB")
    return data


def extract_elf(data, member):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        matches = []
        for info in archive.infolist():
            name = info.filename if "/" in member else Path(info.filename).name
            if not info.is_dir() and name.lower() == member.lower():
                matches.append(info)
        if len(matches) != 1 or matches[0].file_size > MAX_ELF:
            raise ValueError("missing, ambiguous or oversized archive member")
        return archive.read(matches[0])


def install_elf(dest, url, digest, member):
    # A GitHub digest identifies the release asset, which may be an archive.
    local = dest.read_bytes() if dest.is_file() else None
    if not member and digest and local and local.startswith(b"\x7fELF"):
        checksum = hashlib.sha256(local).hexdigest()
        if digest == f"sha256:{checksum}":
            return checksum
    data = fetch_asset(url)
    checksum = hashlib.sha256(data).hexdigest()
    if digest and digest != f"sha256:{checksum}":
        raise ValueError("release asset checksum mismatch")
    if member:
        data = extract_elf(data, member)
        checksum = hashlib.sha256(data).hexdigest()
    if not data.startswith(b"\x7fELF"):
        raise ValueError("invalid ELF header")
    if data != local:
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(".tmp")
        temp.write_bytes(data)
        temp.replace(dest)
    return checksum


def mirror_project(item):
    repo = github_repo(direct_url(item.get("source")))
    if not repo or "/".join(repo).lower() == "itsplk/ps5-payloads-mirror":
        raise ValueError("missing original GitHub project")
    release = project_release(*repo)
    if not release:
        raise ValueError("no project release")
    tag = release["tag_name"]
    date = release["published_at"][:10]
    if tag in (".", "..") or not re.fullmatch(r"[A-Za-z0-9._+-]+", tag) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError("invalid release tag or date")
    asset = select_asset(item, release)
    url = project_asset_url(repo, release, asset)
    stem = item["name"]
    if not re.fullmatch(r"[A-Za-z0-9._-]+", stem):
        stem = item.get("id") or repo[1]
    if not re.fullmatch(r"[A-Za-z0-9._-]+", stem):
        raise ValueError("invalid file name")
    ext = ".bin" if asset["name"].lower().endswith(".bin") else ".elf"
    filename = f"{stem}_{tag}{ext}"
    checksum = install_elf(ELF_DIR / filename, url, asset.get("digest"), item.get("extract_file"))
    return dict(item, version=tag, last_update=date, filename=filename, source_direct=url,
                checksum=checksum, url=f"{ELF_RAW}/{filename}")


def main():
    previous = load_payloads(OUTPUT)
    catalog = fetch_json(UPSTREAM_V2)
    if not isinstance(catalog, dict) or not isinstance(catalog.get("payloads"), list):
        raise ValueError("Upstream catalog is not a payloads_v2 document")
    icons_doc = fetch_json(UPSTREAM_ICONS)
    icons = icons_doc.get("icons", {}) if isinstance(icons_doc, dict) else {}
    if not isinstance(icons_doc, dict) or not isinstance(icons, dict):
        raise ValueError("Upstream icons.json is not an icon catalog")
    mirrored = []
    for item in catalog["payloads"]:
        try:
            mirrored.append(mirror_project(item))
        except (OSError, HTTPException, ValueError, KeyError, TypeError, re.error, zipfile.BadZipFile, RuntimeError) as exc:
            print(f"  Cannot update {item['name']}: {exc}")
            mirrored.append({"name": item["name"]})
    mirrored = sync_catalog(previous, mirrored, ELF_DIR)
    shown = []
    for item in mirrored:
        repo = github_repo(direct_url(item.get("source")))
        page = with_project_page(item, fetch_readme(*repo) if repo else "")
        page["url"] = item.get("source_direct") or item["url"]
        shown.append(page)
    atomic_json(ICONS_JSON, icons_doc)
    atomic_json(OUTPUT, proxy_catalog({
        "name": catalog_name(OUTPUT, catalog.get("name") or "PS5 Payloads"),
        "icons_url": "icons.json",
        "payloads": mirrored,
    }))
    table, files = render_table(shown, icons)
    write_icons(files)
    content = README.read_text(encoding="utf-8") if README.exists() else ""
    README.write_text(update_readme_text(content, table), encoding="utf-8")


if __name__ == "__main__":
    main()
