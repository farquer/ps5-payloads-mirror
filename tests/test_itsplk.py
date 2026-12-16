import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "itsPLK"))
import update_itsplk

class ItsplkTests(unittest.TestCase):
    def test_project_page_fills_description_and_firmware(self):
        item = {"name": "ps5upload", "description": "catalog", "source": "https://github.com/phantomptr/ps5upload/releases"}
        readme = '<img alt="firmware" src="https://img.shields.io/badge/PS5_firmware-1.00_–_14.10_supported_•_5.10,_9.60_&_13.60_tested-brightgreen" />'
        updated = update_itsplk.with_project_page(item, readme)
        self.assertEqual(updated["description"], update_itsplk.HOMEPAGE_SUMMARY["ps5upload"])
        self.assertEqual(updated["firmware"], "1.00–14.10（5.10、9.60、13.60 已测试）")
        self.assertEqual(item["description"], "catalog")

    def test_firmware_reads_homepage_support_statements(self):
        cases = [
            ("Supports firmwares <b>6.00&ndash;13.60</b>.", "6.00–13.60"),
            ("A PS5 able to run payloads (Jailbroken 1.00 - 13.60).", "1.00–13.60"),
            ("Tested on firmware **11.60**.", "11.60 已测试"),
            ("**Compatibility:** Supports all Jailbroken PS5 firmwares running **[Kstuff-lite v1.07+](https://github.com/EchoStretch/kstuff-lite)**.", "全部已折腾固件（需 kstuff-lite v1.07+）"),
            ("FW  4.03 about 20 MB/s", "未声明"),
        ]
        for text, expected in cases:
            self.assertEqual(update_itsplk.firmware_from_readme(text), expected, text)
        self.assertIsNone(update_itsplk.github_repo("https://git.etawen.dev/earthonion/garlic-savemgr/releases"))
        with self.assertRaises(ValueError):
            update_itsplk.fetch_text("https://example.com/README.md")

    def test_fetch_rejects_unexpected_url(self):
        with self.assertRaises(ValueError):
            update_itsplk.fetch_json("https://example.com/payloads_v2.json")

    def test_table_matches_existing_columns_and_proxied_links(self):
        icon = "data:image/png;base64,aGVsbG8="
        payloads = [{
            "name": "Demo|Name",
            "version": "v1",
            "description": "line\ntwo",
            "last_update": "2026-11-20",
            "source": "https://gh-proxy.farquer.eu.org/https://github.com/someone/demo/releases",
            "url": "https://gh-proxy.farquer.eu.org/https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/Demo.elf",
            "icon_key": "abc",
        }]
        table, files = update_itsplk.render_table(payloads, {"abc": icon})
        self.assertTrue(table.startswith("| 图标 | 名称 | 版本 | 说明 | 支持固件 | 最近更新 | 源码 | 下载 |"))
        self.assertIn("**Demo\\|Name**", table)
        self.assertIn("line two", table)
        self.assertIn("| 未声明 |", table)
        self.assertIn("itsPLK/icon/Demo_Name.png", table)
        self.assertNotIn("gh-proxy.farquer.eu.org", table)
        self.assertIn("https://github.com/someone/demo/releases", table)
        self.assertIn("https://github.com/itsPLK/ps5-payloads-mirror/releases/download/payloads-mirror/Demo.elf", table)
        self.assertEqual(files["Demo_Name.png"], b"hello")

    def test_readme_update_keeps_existing_table_and_usage(self):
        content = """## 使用方式

### itsPLK 官方源国内加速

https://gh-proxy.farquer.eu.org/https://raw.githubusercontent.com/farquer/ps5-payloads-mirror/main/payloads_itsplk_ghproxy.json

## 注意

keep me

<!-- PAYLOADS_START -->
local table
<!-- PAYLOADS_END -->

### itsPLK 官方源
"""
        updated = update_itsplk.update_readme_text(content, "| row |")
        self.assertIn("local table", updated)
        self.assertIn("keep me", updated)
        self.assertIn("### itsPLK 官方源国内加速", updated)
        self.assertIn("## itsPLK 国内加速", updated)
        self.assertNotIn("\n### itsPLK 官方源\n", updated)
        self.assertEqual(updated.count("payloads_itsplk_ghproxy.json"), 1)
        again = update_itsplk.update_readme_text(updated, "| next |")
        self.assertIn("| next |", again)
        self.assertNotIn("| row |", again)
        self.assertEqual(again.count("## itsPLK 国内加速"), 1)

    def test_sync_catalog_updates_ghproxy_and_removes_old_elfs(self):
        with tempfile.TemporaryDirectory() as temporary:
            elf_dir = Path(temporary)
            (elf_dir / "Demo_v1.elf").write_bytes(b"old")
            (elf_dir / "Demo_v0.elf").write_bytes(b"older")
            (elf_dir / "Gone_v1.elf").write_bytes(b"gone")
            (elf_dir / "Kept_v2.elf").write_bytes(b"missing-new")
            previous = [
                {"name": "Demo", "filename": "Demo_v1.elf", "version": "v1"},
                {"name": "Gone", "filename": "Gone_v1.elf", "version": "v1"},
                {"name": "Kept", "filename": "Kept_v2.elf", "version": "v2"},
            ]
            current = [
                {"name": "Demo", "filename": "Demo_v2.elf", "version": "v2"},
                {"name": "Fresh", "filename": "Fresh_v1.elf", "version": "v1"},
                {"name": "Kept", "filename": "Kept_v3.elf", "version": "v3"},
            ]
            (elf_dir / "Demo_v2.elf").write_bytes(b"new")
            (elf_dir / "Fresh_v1.elf").write_bytes(b"fresh")
            synced = update_itsplk.sync_catalog(previous, current, elf_dir)
            self.assertEqual([item["filename"] for item in synced], ["Demo_v2.elf", "Fresh_v1.elf", "Kept_v2.elf"])
            self.assertEqual(sorted(path.name for path in elf_dir.iterdir()), ["Demo_v2.elf", "Fresh_v1.elf", "Kept_v2.elf"])


class ProjectReleaseTests(unittest.TestCase):
    source = "https://github.com/example/demo/releases"
    elf = b"\x7fELFproject"

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        paths = patch.multiple(update_itsplk, OUTPUT=root / "payloads_ghproxy.json",
                               ELF_DIR=root / "elf", ICON_DIR=root / "icon",
                               ICONS_JSON=root / "icons.json", README=root / "README.md")
        paths.start()
        self.addCleanup(paths.stop)
        self.entry = {
            "id": "demo", "name": "Demo", "filename": "Demo_v1.elf",
            "url": "https://github.com/itsPLK/ps5-payloads-mirror/releases/download/mirror/Demo_v1.elf",
            "source": self.source, "source_direct": self.source + "/download/v1/stale.elf",
            "description": "original", "last_update": "2020-01-01", "version": "v1",
            "category": "Demo", "checksum": "stale", "icon_key": "abc",
        }
        self.release = {"tag_name": "v2", "published_at": "2026-01-02T12:00:00Z",
                        "assets": [self.asset("demo-v2.elf")]}

    def asset(self, name):
        return {"name": name, "browser_download_url": self.source + "/download/v2/" + name}

    def test_release_lookup_uses_github_api_then_project_pages(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "test"}), \
             patch.object(update_itsplk, "get_latest_release", side_effect=[self.release, None]) as api, \
             patch.object(update_itsplk, "github_latest_from_pages", return_value=self.release) as pages:
            self.assertEqual(update_itsplk.project_release("example", "demo"), self.release)
            api.assert_called_once_with("github.com", "example", "demo")
            pages.assert_not_called()
            self.assertEqual(update_itsplk.project_release("example", "demo"), self.release)
            pages.assert_called_once_with("example", "demo")

    def sync(self, entries):
        upstream = {"name": "upstream", "payloads": entries}
        with patch.object(update_itsplk, "fetch_json", side_effect=[upstream, {"icons": {}}]), \
             patch.object(update_itsplk, "project_release", return_value=self.release) as lookup, \
             patch.object(update_itsplk, "fetch_readme", return_value=""), \
             patch.object(update_itsplk, "fetch_asset", return_value=self.elf) as download:
            update_itsplk.main()
        return json.loads(update_itsplk.OUTPUT.read_text()), lookup, download

    def test_release_replaces_only_file_and_version_metadata(self):
        update_itsplk.OUTPUT.write_text('{"name":"local","payloads":[]}')
        result, lookup, download = self.sync([self.entry])
        lookup.assert_called_once_with("example", "demo")
        direct = self.source + "/download/v2/demo-v2.elf"
        download.assert_called_once_with(direct)
        expected = dict(self.entry, filename="Demo_v2.elf", version="v2", last_update="2026-01-02",
                        checksum=hashlib.sha256(self.elf).hexdigest(), source_direct=direct,
                        url=f"https://cdn.jsdelivr.net/gh/{update_itsplk._slug}@main/itsPLK/elf/Demo_v2.elf")
        self.assertEqual(result, {"name": "local", "icons_url": "icons.json", "payloads": [expected]})
        self.assertEqual(list(result["payloads"][0]), list(self.entry))
        self.assertEqual((update_itsplk.ELF_DIR / "Demo_v2.elf").read_bytes(), self.elf)
        readme = update_itsplk.README.read_text()
        self.assertIn("v2", readme)
        self.assertIn(direct, readme)
        self.assertNotIn(self.entry["url"], readme)

    def test_failed_lookup_keeps_installed_only_and_honors_removal(self):
        old, _, _ = self.sync([self.entry])
        self.release = None
        result, _, download = self.sync([self.entry, dict(self.entry, name="Fresh")])
        download.assert_not_called()
        self.assertEqual(result, old)
        self.assertNotIn("Fresh", update_itsplk.README.read_text())
        self.assertEqual(self.sync([])[0]["payloads"], [])
        self.assertEqual(list(update_itsplk.ELF_DIR.iterdir()), [])

    def test_project_updates_without_catalog_version_change(self):
        self.sync([self.entry])
        self.release["tag_name"] = "v3"
        asset = self.asset("demo.elf")
        asset["browser_download_url"] = self.source + "/download/v3/demo.elf"
        self.release["assets"] = [asset]
        result, _, download = self.sync([self.entry])
        download.assert_called_once_with(asset["browser_download_url"])
        self.assertEqual(result["payloads"][0]["version"], "v3")
        self.assertEqual([p.name for p in update_itsplk.ELF_DIR.iterdir()], ["Demo_v3.elf"])

    def test_wrong_origin_or_invalid_elf_never_replaces_existing_file(self):
        old, _, _ = self.sync([self.entry])
        self.elf = b"not an ELF"
        self.assertEqual(self.sync([self.entry])[0], old)
        self.assertEqual((update_itsplk.ELF_DIR / "Demo_v2.elf").read_bytes(), b"\x7fELFproject")
        self.release["assets"][0]["browser_download_url"] = self.entry["url"]
        result, _, download = self.sync([self.entry])
        download.assert_not_called()
        self.assertEqual(result, old)

    def test_asset_pattern_and_zip_member(self):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("sub/Demo.elf", self.elf)
            z.writestr("extra.elf", b"other")
        self.elf = archive.getvalue()
        self.release["assets"] = [self.asset("extra.zip"), self.asset("demo.zip")]
        self.release["assets"][1]["digest"] = "sha256:" + hashlib.sha256(self.elf).hexdigest()
        entry = dict(self.entry, asset_pattern="demo", extract_file="demo.elf")
        result, _, download = self.sync([entry])
        download.assert_called_once_with(self.source + "/download/v2/demo.zip")
        item = result["payloads"][0]
        self.assertEqual(item["filename"], "Demo_v2.elf")
        self.assertEqual(item["checksum"], hashlib.sha256(b"\x7fELFproject").hexdigest())

    def test_same_tag_uses_project_digest_and_detects_replacement(self):
        asset = self.release["assets"][0]
        asset["digest"] = "sha256:" + hashlib.sha256(self.elf).hexdigest()
        old, _, _ = self.sync([self.entry])
        _, _, download = self.sync([self.entry])
        download.assert_not_called()
        asset["digest"] = "sha256:" + "0" * 64
        self.assertEqual(self.sync([self.entry])[0], old)
        self.elf = b"\x7fELFchanged"
        asset["digest"] = "sha256:" + hashlib.sha256(self.elf).hexdigest()
        result, _, download = self.sync([self.entry])
        download.assert_called_once()
        self.assertNotEqual(result, old)
        self.assertEqual((update_itsplk.ELF_DIR / "Demo_v2.elf").read_bytes(), self.elf)

    def test_renamed_project_and_bin_with_elf_header(self):
        self.release["html_url"] = self.source + "/tag/v2"
        self.release["assets"] = [self.asset("Demo.bin")]
        entry = dict(self.entry, source="https://github.com/example/old/releases")
        result, lookup, _ = self.sync([entry])
        lookup.assert_called_once_with("example", "old")
        self.assertEqual(result["payloads"][0]["filename"], "Demo_v2.bin")

    def test_ambiguous_assets_and_mirror_source_are_skipped(self):
        self.release["assets"] = [self.asset("a.elf"), self.asset("b.elf")]
        result, _, download = self.sync([self.entry])
        self.assertEqual(result["payloads"], [])
        download.assert_not_called()
        entry = dict(self.entry, source="https://github.com/itsPLK/ps5-payloads-mirror/releases")
        _, lookup, download = self.sync([entry])
        lookup.assert_not_called()
        download.assert_not_called()

if __name__ == "__main__":
    unittest.main()
