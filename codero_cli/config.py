"""Konfigurasi repository kurikulum Codero Python."""

import os

DEFAULT_REPO_OWNER = "Nvl123"
DEFAULT_REPO_NAME = "codero-python"
DEFAULT_BRANCH = "main"

# URL deployment Vercel project (ganti setelah deploy pertama, atau set env CODERO_API_URL).
DEFAULT_API_URL = "https://codero-python.vercel.app"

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


def get_api_base_url() -> str:
    env_url = os.environ.get("CODERO_API_URL", "").strip()
    return (env_url or DEFAULT_API_URL).rstrip("/")


def get_archive_zip_url() -> str:
    slug = get_repo_slug()
    branch = get_branch()
    return f"https://github.com/{slug}/archive/refs/heads/{branch}.zip"


def get_pip_upgrade_url() -> str:
    return get_archive_zip_url()
