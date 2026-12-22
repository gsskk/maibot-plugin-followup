"""宿主 manifest 校验(manifest_validator.PluginManifest)不通过时整个插件目录被跳过,只在宿主日志里留一行。"""

import json
import re
import tomllib

from tests.conftest import PLUGIN_DIR


def _manifest() -> dict:
    return json.loads((PLUGIN_DIR / "_manifest.json").read_text(encoding="utf-8"))


def test_manifest_has_host_required_keys():
    m = _manifest()
    required = {
        "manifest_version",
        "id",
        "version",
        "name",
        "description",
        "author",
        "license",
        "urls",
        "host_application",
        "sdk",
        "capabilities",
        "i18n",
    }
    assert required <= m.keys(), sorted(required - m.keys())
    assert m["author"].get("name") and m["author"].get("url")
    assert re.match(r"^https?://", m["urls"].get("repository", ""))


def test_manifest_declares_capabilities_the_plugin_calls():
    assert set(_manifest()["capabilities"]) == {"message.get_by_id"}


def test_repository_root_has_required_official_files():
    assert (PLUGIN_DIR / "_manifest.json").is_file()
    assert (PLUGIN_DIR / "plugin.py").is_file()
    license_file = PLUGIN_DIR / "LICENSE"
    assert license_file.is_file()
    license_id = "LicenseRef-MITNC-1.0"
    assert f"SPDX-License-Identifier: {license_id}" in license_file.read_text(encoding="utf-8").splitlines()
    assert _manifest()["license"] == license_id
    project = tomllib.loads((PLUGIN_DIR / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["license"] == license_id


def test_manifest_versions_pass_market_validation():
    # 插件中心 CI 拒收前两段为 99/999 的版本号:范围要按实际验证过的版本写,不能写成占位的无限上限。
    m = _manifest()
    values = [m["version"]] + [m[f][b] for f in ("host_application", "sdk") for b in ("min_version", "max_version")]
    for value in values:
        assert re.fullmatch(r"\d+\.\d+\.\d+", value), value
        assert not {"99", "999"} & set(value.split(".")[:2]), value
