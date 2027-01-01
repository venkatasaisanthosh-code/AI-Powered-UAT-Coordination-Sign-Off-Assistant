import ipaddress
import os
from typing import Any
from urllib.parse import urlsplit

import httpx


class JiraAdapter:
    def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Bug",
        severity: str = "Major",
        custom_fields: dict[str, Any] | None = None,
    ) -> tuple[str, str, dict[str, Any]]:
        """
        Creates an issue in Jira.
        Returns: (external_key, external_url, raw_response)
        """
        raise NotImplementedError

    def get_issue_status(self, external_key: str) -> str:
        """
        Retrieves current issue status from Jira.
        """
        raise NotImplementedError


class LiveJiraAdapter(JiraAdapter):
    def __init__(self, base_url: str, email: str, api_token: str):
        self.base_url = validate_jira_base_url(base_url).rstrip("/")
        self.email = email
        self.api_token = api_token

    def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Bug",
        severity: str = "Major",
        custom_fields: dict[str, Any] | None = None,
    ) -> tuple[str, str, dict[str, Any]]:
        url = f"{self.base_url}/rest/api/3/issue"
        auth = (self.email, self.api_token)

        # Jira Cloud ADF format or simple text
        payload = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [{"type": "text", "text": description}],
                        }
                    ],
                },
                "issuetype": {"name": issue_type},
            }
        }
        if custom_fields:
            payload["fields"].update(custom_fields)

        with httpx.Client(
            timeout=10.0, follow_redirects=False, trust_env=False
        ) as client:
            resp = client.post(url, json=payload, auth=auth)
            resp.raise_for_status()
            data = resp.json()
            key = data.get("key", f"{project_key}-UNKNOWN")
            browse_url = f"{self.base_url}/browse/{key}"
            return key, browse_url, data

    def get_issue_status(self, external_key: str) -> str:
        url = f"{self.base_url}/rest/api/3/issue/{external_key}?fields=status"
        auth = (self.email, self.api_token)
        with httpx.Client(
            timeout=10.0, follow_redirects=False, trust_env=False
        ) as client:
            resp = client.get(url, auth=auth)
            resp.raise_for_status()
            data = resp.json()
            status_name = (
                data.get("fields", {}).get("status", {}).get("name", "Unknown")
            )
            return status_name


class SandboxJiraAdapter(JiraAdapter):
    """
    Deterministic local sandbox adapter for Jira issue syncing.
    Used when live enterprise Jira credentials are not configured in environment.
    Clearly tags the issue as simulated and assigns a deterministic ticket identifier (SANDBOX-KEY-101).
    """

    _counter = 100

    def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Bug",
        severity: str = "Major",
        custom_fields: dict[str, Any] | None = None,
    ) -> tuple[str, str, dict[str, Any]]:
        SandboxJiraAdapter._counter += 1
        ticket_key = f"SANDBOX-{project_key}-{SandboxJiraAdapter._counter}"
        simulated_url = f"https://jira-sandbox.internal/browse/{ticket_key}"
        raw_meta = {
            "adapter": "SandboxJiraAdapter",
            "is_simulated": True,
            "project": project_key,
            "summary": summary,
            "issue_type": issue_type,
            "severity": severity,
            "custom_fields": custom_fields or {},
        }
        return ticket_key, simulated_url, raw_meta

    def get_issue_status(self, external_key: str) -> str:
        return "In Progress"


def get_jira_adapter() -> JiraAdapter:
    url = os.getenv("JIRA_URL", "").strip()
    email = os.getenv("JIRA_EMAIL", "").strip()
    token = os.getenv("JIRA_API_TOKEN", "").strip()

    if url and email and token:
        return LiveJiraAdapter(base_url=url, email=email, api_token=token)

    # In production, require live Jira if configured or if live mode demanded
    if os.getenv("FASTAPI_ENV") == "production" and (
        url or os.getenv("ACCEPTIQ_REQUIRE_LIVE_JIRA", "false").lower() == "true"
    ):
        raise RuntimeError(
            "Live enterprise Jira credentials (JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN) are incomplete or missing. Silent fallback to sandbox is prohibited in production."
        )

    return SandboxJiraAdapter()


def validate_jira_base_url(base_url: str) -> str:
    """Accept Jira Cloud by default; require an explicit host allowlist for Data Center."""
    parsed = urlsplit(base_url.strip())
    host = (parsed.hostname or "").rstrip(".").lower()
    if (
        parsed.scheme != "https"
        or not host
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or parsed.port not in (None, 443)
    ):
        raise ValueError(
            "Jira URL must be an HTTPS origin without credentials, query, fragment, or custom port"
        )

    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
    ):
        raise ValueError("Jira URL cannot target a private or reserved IP address")

    configured_hosts = {
        item.strip().rstrip(".").lower()
        for item in os.getenv("JIRA_ALLOWED_HOSTS", "").split(",")
        if item.strip()
    }
    if host not in configured_hosts and not host.endswith(".atlassian.net"):
        raise ValueError(
            "Jira host must be *.atlassian.net or listed in JIRA_ALLOWED_HOSTS"
        )
    if host == "atlassian.net":
        raise ValueError(
            "Jira Cloud host must be a project-specific *.atlassian.net hostname"
        )
    return base_url.strip().rstrip("/")
