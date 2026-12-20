"""Konfigurasi repository kurikulum Codero Python."""

import os
import time

DEFAULT_REPO_OWNER = "Nvl123"
DEFAULT_REPO_NAME = "codero-python"
DEFAULT_BRANCH = "main"

MARKER_FILENAME = ".codero-week.json"


def get_repo_slug() -> str:
    env_repo = os.environ.get("CODERO_REPO", "").strip()
    if env_repo:
        return env_repo.strip("/")
    return f"{DEFAULT_REPO_OWNER}/{DEFAULT_REPO_NAME}"


def get_branch() -> str:
    env_branch = os.environ.get("CODERO_BRANCH", "").strip()
    return env_branch or DEFAULT_BRANCH


def get_local_repo_override() -> str:
    return os.environ.get("CODERO_LOCAL_REPO", "").strip()


def get_manifest_url() -> str:
    slug = get_repo_slug()
    branch = get_branch()
    bust = int(time.time())
    return f"https://raw.githubusercontent.com/{slug}/{branch}/weeks/manifest.json?t={bust}"


def get_archive_zip_url() -> str:
    slug = get_repo_slug()
    branch = get_branch()
    return f"https://github.com/{slug}/archive/refs/heads/{branch}.zip"


def get_pip_upgrade_url() -> str:
    return get_archive_zip_url()
