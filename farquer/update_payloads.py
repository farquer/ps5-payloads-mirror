import json
import subprocess
import re
import hashlib
import urllib.error
import urllib.parse
import urllib.request
import sys
import os
import base64
import zipfile
import tempfile
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if ROOT.name in ("farquer", "itsPLK"):
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
from catalog import save_catalog, load_catalog, payload_icon

JSON_FILE = str(ROOT / "farquer" / "payloads.json")
PAYLOADS_DIR = str(ROOT / "farquer" / "elf")
_slug = os.environ.get("GITHUB_REPOSITORY", "farquer/ps5-payloads-mirror")
MIRROR_OWNER, MIRROR_REPO = _slug.split("/", 1)
ELF_URL = f"https://raw.githubusercontent.com/{MIRROR_OWNER}/{MIRROR_REPO}/main/farquer/elf"
V2_URL = f"https://raw.githubusercontent.com/{MIRROR_OWNER}/{MIRROR_REPO}/main/farquer/payloads.json"
GHPROXY_URL = f"https://cdn.jsdelivr.net/gh/{MIRROR_OWNER}/{MIRROR_REPO}@main/farquer/payloads_ghproxy.json"
ITSPLK_URL = f"https://cdn.jsdelivr.net/gh/{MIRROR_OWNER}/{MIRROR_REPO}@main/itsPLK/payloads_ghproxy.json"
STATS_FILE = str(ROOT / "farquer" / "download_stats.json")

def get_repo_info(url):
    # Extract domain, owner and repo from various Git URL formats
    match = re.search(r"https?://([^/]+)/([^/]+)/([^/]+)", url)
    if match:
        domain = match.group(1)
        owner = match.group(2)
        repo = match.group(3).rstrip('/')
        if repo.endswith('.git'):
            repo = repo[:-4]
        if repo == 'releases':
            parts = url.split('/')
            try:
                idx = parts.index(domain)
                owner = parts[idx+1]
                repo = parts[idx+2]
            except ValueError:
                pass
        return domain, owner, repo
    return None, None, None

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def github_latest_from_pages(owner, repo):
    latest = f"https://github.com/{owner}/{repo}/releases/latest"
    request = urllib.request.Request(latest, headers={"User-Agent": "ps5-payloads-mirror"})
    try:
        urllib.request.build_opener(_NoRedirect).open(request, timeout=30).read(1)
        return None
    except urllib.error.HTTPError as exc:
        if exc.code not in (301, 302, 303, 307, 308):
            raise
        location = exc.headers.get("Location") or ""
    matched = re.fullmatch(
        rf"https://github\.com/{re.escape(owner)}/{re.escape(repo)}/releases/tag/([^/?#]+)",
        location,
    )
    if matched:
        tag = urllib.parse.unquote(matched.group(1))
    elif location == f"https://github.com/{owner}/{repo}/releases":
        listing = urllib.request.Request(location, headers={"User-Agent": "ps5-payloads-mirror"})
        with urllib.request.urlopen(listing, timeout=30) as response:
            page = response.read(1_000_000).decode("utf-8", "replace")
        found = re.search(rf"/{re.escape(owner)}/{re.escape(repo)}/releases/tag/([^\"#?]+)", page)
        tag = urllib.parse.unquote(found.group(1)) if found else ""
    else:
        return None
    if not re.fullmatch(r"[A-Za-z0-9._+-]+", tag):
        return None
    quoted = urllib.parse.quote(tag)
    page = urllib.request.Request(
        f"https://github.com/{owner}/{repo}/releases/tag/{quoted}",
        headers={"User-Agent": "ps5-payloads-mirror"},
    )
    with urllib.request.urlopen(page, timeout=30) as response:
        html = response.read(1_000_000).decode("utf-8", "replace")
    published = re.search(r'datetime="(\d{4}-\d{2}-\d{2}T[^"]+)"', html)
    assets_request = urllib.request.Request(
        f"https://github.com/{owner}/{repo}/releases/expanded_assets/{quoted}",
        headers={"User-Agent": "ps5-payloads-mirror"},
    )
    with urllib.request.urlopen(assets_request, timeout=30) as response:
        assets_html = response.read(1_000_000).decode("utf-8", "replace")
    prefix = f"/{owner}/{repo}/releases/download/{quoted}/"
    assets = []
    for href, name in re.findall(
        r'href="([^"]+)"[^>]*>\s*<span class="text-bold">([^<]+)</span>',
        assets_html,
    ):
        if not href.startswith(prefix):
            continue
        assets.append({"name": name, "browser_download_url": "https://github.com" + href})
    return {
        "tag_name": tag,
        "published_at": published.group(1) if published else "",
        "assets": assets,
    }

def get_latest_release(domain, owner, repo):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", owner or "") or not re.fullmatch(r"[A-Za-z0-9_.-]+", repo or ""):
        print(f"Error fetching {domain}/{owner}/{repo}: invalid repository name")
        return None
    if domain != "github.com" and not re.fullmatch(r"[A-Za-z0-9.-]+", domain or ""):
        print(f"Error fetching {domain}/{owner}/{repo}: invalid domain")
        return None
    try:
        if domain == "github.com":
            try:
                cmd = ["gh", "api", f"repos/{owner}/{repo}/releases/latest"]
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                return json.loads(result.stdout)
            except FileNotFoundError:
                return github_latest_from_pages(owner, repo)
        api_url = f"https://{domain}/api/v1/repos/{owner}/{repo}/releases/latest"
        req = urllib.request.Request(api_url, headers={"User-Agent": "ps5-payloads-mirror"})
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as e:
        print(f"Error fetching {domain}/{owner}/{repo}: {e}")
        return None

def download_file(url, filename):
    if not os.path.exists(PAYLOADS_DIR):
        os.makedirs(PAYLOADS_DIR)
    
    filepath = os.path.join(PAYLOADS_DIR, filename)
    print(f"  Downloading {filename}...")
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            with open(filepath, 'wb') as f:
                f.write(response.read())
        return True
    except Exception as e:
        print(f"  Error downloading {filename}: {e}")
        return False

def calculate_checksum(filepath):
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(8192)
                if not chunk:
                    break
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        print(f"  Error calculating checksum: {e}")
        return None

def reorder_item(item):
    order = ["name", "filename", "url", "source", "source_direct", "asset_pattern", "extract_file", "description", "firmware", "last_update", "version", "category", "checksum", "icon_key"]
    new_item = {}
    for key in order:
        if key in item:
            new_item[key] = item[key]
    for key in item:
        if key not in new_item:
            new_item[key] = item[key]
    return new_item

def readme_icon(item):
    data = payload_icon(item)
    if not data or "," not in data:
        return ""
    header, encoded = data.split(",", 1)
    ext = {"png": "png", "jpeg": "jpg", "svg+xml": "svg"}.get(header.split("/")[-1].split(";")[0])
    if not ext:
        return ""
    directory = str(ROOT / "farquer" / "icon")
    os.makedirs(directory, exist_ok=True)
    filename = re.sub(r"[^A-Za-z0-9._-]", "_", item.get("name", "icon")) + "." + ext
    image = base64.b64decode(encoded)
    with open(os.path.join(directory, filename), "wb") as icon_file:
        icon_file.write(image)
    revision = hashlib.sha256(image).hexdigest()[:12]
    url = f"https://raw.githubusercontent.com/{MIRROR_OWNER}/{MIRROR_REPO}/main/farquer/icon/{filename}?v={revision}"
    return f'<img src="{url}" width="128" alt="">'

def update_readme():
    try:
        payloads = load_catalog()
    except Exception:
        print(f"Error: {JSON_FILE} not found. Cannot update README.")
        return

    table_rows = [
        "| 图标 | 名称 | 版本 | 说明 | 支持固件 | 最近更新 | 源码 | 下载 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |"
    ]
    
    for item in payloads:
        name = item.get("name", "Unknown")
        version = item.get("version", "Unknown")
        description = item.get("description", "") or "未提供说明"
        firmware = item.get("firmware") or "未声明"
        last_update = item.get("last_update", "Unknown")
        source = item.get("source", "#")
        url = item.get("url", "#")
        # Reuse the shortest ASCII name for a shared icon instead of replacing Chinese characters with underscores.
        icon_item = item
        if not name.isascii() and item.get("icon_key"):
            shared = (p for p in payloads if p.get("icon_key") == item["icon_key"] and p["name"].isascii())
            icon_item = min(shared, key=lambda p: len(p["name"]), default=item)
        table_rows.append(
            f"| {readme_icon(icon_item)} | **{name}** | `{version}` | {description} | {firmware} | `{last_update}` | [源码]({source}) | [下载]({url}) |"
        )
        
    table_content = "\n".join(table_rows)
    readme_path = "README.md"
    
    template = f"""# PS5 Payloads 镜像源

自动镜像常用的  PlayStation 5 payload，每小时更新一次，plmgr 能一键安装和识别更新一键更新。

Fork 自 https://github.com/itsPLK/ps5-payloads-mirror. 

---

## 使用方式

可以在 payload manager 中将本仓库以多源方式添加.

### 本仓库扩展源

能直连 github 用 ：{V2_URL}

需要 jsDelivr 加速用：{GHPROXY_URL}

### itsPLK 官方源国内加速

{ITSPLK_URL}

---

## 注意

> [!CAUTION]
> **仅搬运和汇总，未经验证，需要阅读 payload 项目 readme, 风险自行承担。**
>
> **需要联网，但 y2jb 用户务必使用 nanodns 屏蔽 youtube，防止自动更新**

---

## 扩展源 Payload

<!-- PAYLOADS_START -->
{table_content}
<!-- PAYLOADS_END -->

---

## itsPLK 国内加速

基于 https://github.com/itsPLK/ps5-payloads-mirror/blob/main/payloads_v2.json

<!-- ITSPLK_START -->
<!-- ITSPLK_END -->
"""

    if not os.path.exists(readme_path):
        print(f"Creating {readme_path}...")
        with open(readme_path, "w") as f:
            f.write(template)
    else:
        print(f"Updating {readme_path}...")
        with open(readme_path, "r") as f:
            content = f.read()
            
        start_marker = "<!-- PAYLOADS_START -->"
        end_marker = "<!-- PAYLOADS_END -->"
        
        if start_marker in content and end_marker in content:
            pattern = re.compile(f"{start_marker}.*?{end_marker}", re.DOTALL)
            new_content = pattern.sub(f"{start_marker}\\n{table_content}\\n{end_marker}", content)
            with open(readme_path, "w") as f:
                f.write(new_content)
        else:
            print("Markers not found in README.md. Appending table at the end.")
            with open(readme_path, "a") as f:
                f.write(f"\\n## Available Payloads\\n\\n{start_marker}\\n{table_content}\\n{end_marker}\\n")


def get_mirror_assets():
    owner = MIRROR_OWNER
    repo = MIRROR_REPO
    try:
        cmd = ["gh", "api", f"repos/{owner}/{repo}/releases/tags/payloads-mirror"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            release_info = json.loads(result.stdout)
            return {asset["name"] for asset in release_info.get("assets", [])}
    except Exception as e:
        print(f"Error fetching mirror assets: {e}")
    return set()

def cleanup_and_record_stats():
    print("\nChecking for stale release assets to record stats and clean up...")
    owner = MIRROR_OWNER
    repo = MIRROR_REPO
    
    try:
        payloads = load_catalog()
        expected_files = {p["filename"] for p in payloads if "filename" in p}
        
        cmd = ["gh", "api", f"repos/{owner}/{repo}/releases/tags/payloads-mirror"]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        release_info = json.loads(result.stdout)
        
        assets = release_info.get("assets", [])
        
        # Load existing stats
        stats = {}
        if os.path.exists(STATS_FILE):
            try:
                with open(STATS_FILE, "r") as f:
                    stats = json.load(f)
            except Exception:
                pass
                
        deleted_count = 0
        stats_updated = False
        
        for asset in assets:
            asset_name = asset["name"]
            asset_id = asset["id"]
            download_count = asset.get("download_count", 0)
            
            if asset_name not in expected_files:
                print(f"  Recording stats for stale asset: {asset_name} (Downloads: {download_count})...")
                stats[asset_name] = {
                    "download_count": download_count,
                    "deleted_at": datetime.now().strftime("%Y-%m-%d")
                }
                stats_updated = True
                
                print(f"  Removing stale asset: {asset_name} (ID: {asset_id})...")
                del_cmd = ["gh", "api", "-X", "DELETE", f"repos/{owner}/{repo}/releases/assets/{asset_id}"]
                subprocess.run(del_cmd, check=True)
                print(f"  Successfully removed {asset_name}.")
                deleted_count += 1
                
        if stats_updated:
            with open(STATS_FILE, "w") as f:
                json.dump(stats, f, indent=2)
                
        if deleted_count == 0:
            print("  No stale assets to remove.")
        else:
            print(f"  Removed {deleted_count} stale assets and recorded their stats.")
                
    except Exception as e:
        print(f"Error cleaning up release assets: {e}")


def update_payloads(target_name=None):
    os.makedirs(PAYLOADS_DIR, exist_ok=True)
    if not os.path.exists(JSON_FILE):
        print(f"Error: {JSON_FILE} not found.")
        return
    payloads = load_catalog()

    updated = False
    for item in payloads:
        if target_name and item.get("name") != target_name:
            continue

        source = item.get("source")
        if not source:
            # Handle ps5debug case
            if item.get("name") == "ps5debug":
                if not item["url"].startswith(ELF_URL):
                     item["url"] = f"{ELF_URL}/{item['filename']}"
                     updated = True
            continue
            
        domain, owner, repo_name = get_repo_info(source)
        if not owner:
            continue
            
        print(f"Checking {owner}/{repo_name} on {domain}...")
        release = get_latest_release(domain, owner, repo_name)
        if not release:
            continue
            
        assets = release.get("assets", [])
        if not assets:
            continue
            
        asset_pattern = item.get("asset_pattern")
        has_extract = "extract_file" in item
        preferred_ext = ".bin" if "etaHEN" in repo_name else ".elf"
        
        def score_asset(name):
            name_lower = name.lower()
            
            if asset_pattern and not re.search(asset_pattern, name, re.IGNORECASE):
                return -1

            # If we already have extract_file, we might be looking for a zip
            if has_extract and name.endswith(".zip"):
                return 20
                
            if not (name.endswith(".elf") or name.endswith(".bin") or (has_extract and name.endswith(".zip"))):
                if not name.endswith(preferred_ext):
                    return -1
            
            
            score = 0
            if name.endswith(preferred_ext):
                score += 5
            if "ps5" in name_lower:
                score += 10
            if "ps4" in name_lower:
                score -= 10
            
            repo_or_item_name = f"{repo_name} {item.get('name', '')}".lower()
            if "install" in name_lower and "install" not in repo_or_item_name:
                score -= 5
            if "helper" in name_lower and "helper" not in repo_or_item_name:
                score -= 10
            if "stub" in name_lower and "stub" not in repo_or_item_name:
                score -= 10
            
            raw_words = re.findall(r'[a-z0-9]+', repo_or_item_name)
            meaningful_words = [w for w in raw_words if len(w) > 2 and w not in {"ps5", "ps4", "release", "payload"}]
            for w in meaningful_words:
                if w in name_lower:
                    score += 3

            score -= len(name) / 100.0 
            return score

        prev_source = item.get("source_direct", "")
        prev_name = prev_source.split("/")[-1] if prev_source else None
        old_version = item.get("version")
        new_version = release["tag_name"]

        # 1. First check if only the version part of the last file name changed
        selected_asset = None
        if prev_name and old_version and new_version and not any(bad in prev_name.lower() for bad in ["helper", "stub"]):
            old_raw = old_version.lstrip("v")
            new_raw = new_version.lstrip("v")
            expected_names = [
                prev_name.replace(old_version, new_version),
                prev_name.replace(old_raw, new_raw),
                prev_name.replace("v" + old_raw, "v" + new_raw),
                prev_name.replace(old_raw, "v" + new_raw),
                prev_name.replace("v" + old_raw, new_raw),
                prev_name
            ]
            for exp in expected_names:
                for asset in assets:
                    if asset["name"] == exp:
                        if not asset_pattern or re.search(asset_pattern, asset["name"], re.IGNORECASE):
                            selected_asset = asset
                            break
                if selected_asset:
                    break

        # 2. Fallback to scoring if no direct version match
        if not selected_asset:
            best_score = -2
            for asset in assets:
                score = score_asset(asset["name"])
                if score > best_score:
                    best_score = score
                    selected_asset = asset
            if best_score <= -1:
                selected_asset = None
        
        if selected_asset:
            gh_url = selected_asset["browser_download_url"]
            original_filename = selected_asset["name"]
            new_version = release["tag_name"]
            new_date = release["published_at"][:10]
            is_zip = original_filename.endswith(".zip")
            
            proposed_name = repo_name
            final_name = item.get("name", proposed_name)
            
            # Format: final_name_version.ext
            if is_zip:
                ext = "elf"
            else:
                ext = original_filename.rsplit('.', 1)[1] if '.' in original_filename else "bin"
            
            new_filename = f"{final_name}_{new_version}.{ext}"
            
            filepath = os.path.join(PAYLOADS_DIR, new_filename)
            needs_download = (
                item.get("version") != new_version or 
                item.get("filename") != new_filename or
                item.get("source_direct") != gh_url or
                not os.path.exists(filepath)
            )
            
            if needs_download:
                print(f"  Update found: {item.get('version', 'none')} -> {new_version}")
                
                # Delete old file
                if item.get("filename") and item["filename"] != new_filename:
                    old_path = os.path.join(PAYLOADS_DIR, item["filename"])
                    if os.path.exists(old_path):
                        print(f"  Removing old file {item['filename']}...")
                        os.remove(old_path)

                success = False
                extract_file = item.get("extract_file")
                
                if is_zip:
                    print(f"  Processing ZIP update: {original_filename}")
                    with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
                        tmp_path = tmp_file.name
                    
                    try:
                        req = urllib.request.Request(gh_url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(req) as response:
                            with open(tmp_path, 'wb') as f:
                                f.write(response.read())
                        
                        with zipfile.ZipFile(tmp_path, 'r') as z:
                            if not extract_file:
                                elf_files = [f for f in z.namelist() if f.lower().endswith('.elf')]
                                if len(elf_files) == 1:
                                    extract_file = elf_files[0]
                                    print(f"  Auto-detected internal file: {extract_file}")
                                elif len(elf_files) > 1:
                                    print(f"  Error: Multiple .elf files in zip and no extract_file in JSON.")
                                    os.remove(tmp_path)
                                    continue
                                else:
                                    print(f"  Error: No .elf files found in zip.")
                                    os.remove(tmp_path)
                                    continue
                            
                            print(f"  Extracting {extract_file} to {new_filename}...")
                            with z.open(extract_file) as source_f, open(filepath, 'wb') as target_f:
                                shutil.copyfileobj(source_f, target_f)
                        os.remove(tmp_path)
                        success = True
                    except Exception as e:
                        print(f"  Error processing zip update: {e}")
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)
                else:
                    success = download_file(gh_url, new_filename)
                    # If we switched from zip to direct file, remove extract_file
                    if success and "extract_file" in item:
                        del item["extract_file"]

                if success:
                    item["name"] = final_name
                    item["version"] = new_version
                    item["filename"] = new_filename
                    item["url"] = f"{ELF_URL}/{new_filename}"
                    item["source_direct"] = gh_url
                    item["last_update"] = new_date
                    item["checksum"] = calculate_checksum(filepath)
                    if extract_file and is_zip:
                        item["extract_file"] = extract_file
                    updated = True
                else:
                    print(f"  Skipping update due to download failure.")
            else:
                print(f"  Already up to date ({new_version})")
        else:
            print(f"  No suitable asset found for {source}")
                
    for item in payloads:
        if item.get("filename"):
            item["url"] = f"{ELF_URL}/{urllib.parse.quote(item['filename'])}"
            
    payloads.sort(key=lambda x: x.get("last_update", ""), reverse=True)
    payloads = [reorder_item(p) for p in payloads]
    
    save_catalog(payloads)
    
    if updated:
        print(f"\nSuccessfully updated files and sorted {JSON_FILE}")
    else:
        print(f"\nSorted {JSON_FILE} (no new files downloaded).")
        
    update_readme()

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    update_payloads(target)
