from __future__ import annotations

import json
import subprocess
from typing import Any

from notebooklmclix.appconfigx import AppConfigx


class Fetcher:
    @classmethod
    def _run(cls, args: list[str], *, retry_auth: bool = True) -> tuple[int, str, str]:
        cmd = [*AppConfigx.NLM_PY_CMD, *args]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        out = proc.stdout or ""
        err = proc.stderr or ""
        if retry_auth and cls._looks_auth_failure(proc.returncode, out, err):
            cls.login()
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            out = proc.stdout or ""
            err = proc.stderr or ""
        return proc.returncode, out, err

    @classmethod
    def _looks_auth_failure(cls, code: int, out: str, err: str) -> bool:
        text = f"{out}\n{err}".lower()
        if code == 0:
            return False
        keys = ("auth", "login", "unauthorized", "credentials", "not logged")
        return any(k in text for k in keys)

    @classmethod
    def _parse_json(cls, out: str) -> Any:
        text = out.strip()
        if not text:
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            start_list = text.find("[")
            idxs = [i for i in (start, start_list) if i >= 0]
            if not idxs:
                return None
            i = min(idxs)
            return json.loads(text[i:])

    @classmethod
    def login(cls) -> tuple[bool, str]:
        code, out, err = cls._run(["login"], retry_auth=False)
        text = f"{out}{err}"
        if "Already logged in." in text:
            return True, text
        return code == 0, text

    @classmethod
    def list_notebooks(cls) -> tuple[bool, Any, str]:
        code, out, err = cls._run(["list", "--json", "--no-truncate"])
        if code != 0:
            return False, None, err or out
        return True, cls._parse_json(out), out

    @classmethod
    def list_sources(cls, notebook_id: str) -> tuple[bool, Any, str]:
        code, out, err = cls._run(
            ["source", "list", "--notebook", notebook_id, "--json"]
        )
        if code != 0:
            return False, None, err or out
        return True, cls._parse_json(out), out

    @classmethod
    def fetch_notebook_metadata(cls, notebook_id: str) -> tuple[bool, Any, str]:
        code, out, err = cls._run(
            ["metadata", "--notebook", notebook_id, "--json"]
        )
        if code != 0:
            return False, None, err or out
        return True, cls._parse_json(out), out

    @classmethod
    def fetch_notebook_summary(cls, notebook_id: str) -> tuple[bool, Any, str]:
        code, out, err = cls._run(
            ["summary", "--notebook", notebook_id, "--json"]
        )
        if code != 0:
            return False, None, err or out
        data = cls._parse_json(out)
        if isinstance(data, dict) and "summary" in data:
            return True, data.get("summary"), out
        return True, data, out

    @classmethod
    def fetch_source_fulltext(
        cls, source_id: str, notebook_id: str
    ) -> tuple[bool, Any, str]:
        code, out, err = cls._run(
            [
                "source",
                "fulltext",
                source_id,
                "--notebook",
                notebook_id,
                "--json",
            ]
        )
        if code != 0:
            return False, None, err or out
        return True, cls._parse_json(out), out

    @classmethod
    def fetch_source_content(
        cls, source_id: str, notebook_id: str
    ) -> tuple[bool, Any, str]:
        code, out, err = cls._run(
            ["source", "get", source_id, "--notebook", notebook_id, "--json"]
        )
        if code != 0:
            return False, None, err or out
        return True, cls._parse_json(out), out
