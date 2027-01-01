import pytest

from app.modules.issues.jira import LiveJiraAdapter, validate_jira_base_url


def test_jira_cloud_host_is_accepted():
    adapter = LiveJiraAdapter(
        "https://example.atlassian.net", "user@example.com", "test-token"
    )
    assert adapter.base_url == "https://example.atlassian.net"


@pytest.mark.parametrize(
    "url",
    [
        "http://example.atlassian.net",
        "https://localhost",
        "https://127.0.0.1",
        "https://10.0.0.8",
        "https://user:password@example.atlassian.net",
        "https://example.atlassian.net:8443",
    ],
)
def test_jira_rejects_unsafe_origins(url):
    with pytest.raises(ValueError):
        validate_jira_base_url(url)


def test_jira_data_center_host_requires_explicit_allowlist(monkeypatch):
    monkeypatch.setenv("JIRA_ALLOWED_HOSTS", "jira.example.org")
    assert (
        validate_jira_base_url("https://jira.example.org") == "https://jira.example.org"
    )
    with pytest.raises(ValueError):
        validate_jira_base_url("https://other.example.org")
