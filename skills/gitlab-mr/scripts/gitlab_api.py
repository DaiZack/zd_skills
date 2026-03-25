#!/usr/bin/env python3
"""GitLab API helper for self-hosted GitLab instances.

Reads credentials from ~/.git-credentials and derives project info
from the current git remote. All API calls use Python stdlib only.

Usage:
    python gitlab_api.py <command> [options]

Commands:
    mr-details      <mr_iid>                    Get MR metadata
    mr-comments     <mr_iid>                    Get all MR comments (notes)
    mr-discussions  <mr_iid>                    Get threaded discussions
    reply-discussion <mr_iid> <disc_id> <body>  Reply to a discussion thread
    add-mr-note     <mr_iid> <body>             Add a top-level MR comment
    resolve-discussion <mr_iid> <disc_id>       Resolve a discussion thread
    push-branch     <branch>                    Push current branch via git
    current-user                                Show authenticated user info
"""

import argparse
import json
import os
import re
import ssl
import subprocess
import sys
import urllib.parse
import urllib.request


def _get_git_remote_url() -> str:
    """Get the origin remote URL from the current git repo."""
    result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def _parse_gitlab_info(remote_url: str) -> tuple[str, str]:
    """Extract (gitlab_base_url, project_path) from a remote URL.

    Supports both HTTPS and SSH formats:
      https://host/group/subgroup/project.git
      git@host:group/subgroup/project.git
    """
    remote_url = remote_url.rstrip("/")
    remote_url = remote_url.removesuffix(".git")

    # HTTPS format
    m = re.match(r"https?://([^/]+)/(.+)", remote_url)
    if m:
        return f"https://{m.group(1)}", m.group(2)

    # SSH format
    m = re.match(r"git@([^:]+):(.+)", remote_url)
    if m:
        return f"https://{m.group(1)}", m.group(2)

    raise ValueError(f"Cannot parse remote URL: {remote_url}")


def _get_token(host: str) -> str:
    """Read token from ~/.git-credentials for the given host."""
    cred_path = os.path.expanduser("~/.git-credentials")
    if not os.path.exists(cred_path):
        raise FileNotFoundError(
            "~/.git-credentials not found. "
            "Store your GitLab token with: "
            "git credential-store store <<< 'protocol=https\\nhost=HOST\\nusername=USER\\npassword=TOKEN'"
        )

    hostname = host.replace("https://", "").replace("http://", "")
    with open(cred_path) as f:
        for line in f:
            line = line.strip()
            if hostname in line:
                # Format: https://user:token@host
                m = re.match(r"https?://[^:]+:([^@]+)@", line)
                if m:
                    return m.group(1)

    raise ValueError(f"No credentials found for {hostname} in ~/.git-credentials")


class GitLabAPI:
    """Minimal GitLab REST API client using stdlib only."""

    def __init__(self) -> None:
        remote_url = _get_git_remote_url()
        self.base_url, self.project_path = _parse_gitlab_info(remote_url)
        self.token = _get_token(self.base_url)
        self.api_url = f"{self.base_url}/api/v4"
        self.project_encoded = urllib.parse.quote(self.project_path, safe="")

        self._ssl_ctx = ssl.create_default_context()
        self._ssl_ctx.check_hostname = False
        self._ssl_ctx.verify_mode = ssl.CERT_NONE

    def _request(
        self,
        method: str,
        path: str,
        data: dict | None = None,
        params: dict | None = None,
    ) -> dict | list:
        url = f"{self.api_url}{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)

        body = None
        if data is not None:
            body = json.dumps(data).encode("utf-8")

        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("PRIVATE-TOKEN", self.token)
        if body is not None:
            req.add_header("Content-Type", "application/json")

        resp = urllib.request.urlopen(req, context=self._ssl_ctx)
        return json.loads(resp.read())

    def _get(self, path: str, params: dict | None = None) -> dict | list:
        return self._request("GET", path, params=params)

    def _post(self, path: str, data: dict) -> dict | list:
        return self._request("POST", path, data=data)

    def _put(self, path: str, data: dict) -> dict | list:
        return self._request("PUT", path, data=data)

    # ── MR endpoints ──────────────────────────────────────────────

    def mr_details(self, mr_iid: int) -> dict:
        return self._get(f"/projects/{self.project_encoded}/merge_requests/{mr_iid}")

    def mr_notes(self, mr_iid: int) -> list:
        """Get all notes (comments) on an MR, paginated."""
        all_notes: list = []
        page = 1
        while True:
            notes = self._get(
                f"/projects/{self.project_encoded}/merge_requests/{mr_iid}/notes",
                params={"per_page": "100", "page": str(page), "sort": "asc"},
            )
            if not notes:
                break
            all_notes.extend(notes)
            page += 1
        return all_notes

    def mr_discussions(self, mr_iid: int) -> list:
        """Get all threaded discussions on an MR, paginated."""
        all_discussions: list = []
        page = 1
        while True:
            discussions = self._get(
                f"/projects/{self.project_encoded}/merge_requests/{mr_iid}/discussions",
                params={"per_page": "100", "page": str(page)},
            )
            if not discussions:
                break
            all_discussions.extend(discussions)
            page += 1
        return all_discussions

    def reply_to_discussion(self, mr_iid: int, discussion_id: str, body: str) -> dict:
        """Reply to a discussion thread on an MR."""
        return self._post(
            f"/projects/{self.project_encoded}/merge_requests/{mr_iid}/discussions/{discussion_id}/notes",
            data={"body": body},
        )

    def add_mr_note(self, mr_iid: int, body: str) -> dict:
        """Add a top-level note/comment on an MR."""
        return self._post(
            f"/projects/{self.project_encoded}/merge_requests/{mr_iid}/notes",
            data={"body": body},
        )

    def resolve_discussion(self, mr_iid: int, discussion_id: str) -> dict:
        """Resolve a discussion thread."""
        return self._put(
            f"/projects/{self.project_encoded}/merge_requests/{mr_iid}/discussions/{discussion_id}",
            data={"resolved": True},
        )

    def current_user(self) -> dict:
        return self._get("/user")


# ── CLI ───────────────────────────────────────────────────────────


def _print_json(obj: dict | list) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="GitLab MR API helper")
    sub = parser.add_subparsers(dest="command")

    p_mr = sub.add_parser("mr-details")
    p_mr.add_argument("mr_iid", type=int)

    p_notes = sub.add_parser("mr-comments")
    p_notes.add_argument("mr_iid", type=int)

    p_disc = sub.add_parser("mr-discussions")
    p_disc.add_argument("mr_iid", type=int)

    p_reply = sub.add_parser("reply-discussion")
    p_reply.add_argument("mr_iid", type=int)
    p_reply.add_argument("discussion_id")
    p_reply.add_argument("body")

    p_note = sub.add_parser("add-mr-note")
    p_note.add_argument("mr_iid", type=int)
    p_note.add_argument("body")

    p_resolve = sub.add_parser("resolve-discussion")
    p_resolve.add_argument("mr_iid", type=int)
    p_resolve.add_argument("discussion_id")

    sub.add_parser("current-user")

    p_push = sub.add_parser("push-branch")
    p_push.add_argument("branch")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    api = GitLabAPI()

    if args.command == "mr-details":
        _print_json(api.mr_details(args.mr_iid))
    elif args.command == "mr-comments":
        _print_json(api.mr_notes(args.mr_iid))
    elif args.command == "mr-discussions":
        _print_json(api.mr_discussions(args.mr_iid))
    elif args.command == "reply-discussion":
        _print_json(api.reply_to_discussion(args.mr_iid, args.discussion_id, args.body))
    elif args.command == "add-mr-note":
        _print_json(api.add_mr_note(args.mr_iid, args.body))
    elif args.command == "resolve-discussion":
        _print_json(api.resolve_discussion(args.mr_iid, args.discussion_id))
    elif args.command == "current-user":
        _print_json(api.current_user())
    elif args.command == "push-branch":
        subprocess.run(["git", "push", "origin", args.branch], check=True)


if __name__ == "__main__":
    main()
