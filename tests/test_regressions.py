import json
import os
from unittest.mock import Mock

import pytest
from requests import Response, Session

from reddit2text import Reddit2Text


@pytest.mark.parametrize("output_format", ["txt", "json"])
def test_read_only_oauth_and_thread(monkeypatch, output_format):
    """Exercise PRAW itself. No request may leave the test process."""
    calls = []

    def send(session, request, **kwargs):
        calls.append(request.method)
        if len(calls) == 1:
            assert request.url.startswith(
                "https://www.reddit.com/api/v1/access_token"
            )
            assert request.headers["Authorization"].startswith("Basic ")
            assert "grant_type=client_credentials" in str(request.body)
            payload = {
                "access_token": "dummy",
                "token_type": "bearer",
                "expires_in": 3600,
                "scope": "*",
            }
        else:
            assert request.url.startswith(
                "https://oauth.reddit.com/comments/abc123"
            )
            assert request.headers["Authorization"].lower() == "bearer dummy"
            post = dict(
                id="abc123",
                title="Synthetic",
                selftext="",
                score=1,
                num_comments=0,
                author="tester",
                created_utc=1704067200.0,
            )
            payload = [
                {
                    "kind": "Listing",
                    "data": {"children": [{"kind": "t3", "data": post}]},
                },
                {"kind": "Listing", "data": {"children": []}},
            ]
        response = Response()
        response.request = request
        response.url = request.url
        response.status_code = 200
        response.headers["Content-Type"] = "application/json"
        response._content = json.dumps(payload).encode()
        return response

    monkeypatch.setattr(Session, "send", send)
    client = Reddit2Text("id", "secret", "test-agent", format=output_format)
    assert client._praw_reddit.read_only
    output = client.textualize_post(
        "https://www.reddit.com/r/test/comments/abc123/"
    )
    if output_format == "json":
        post = json.loads(output)["post"]
        assert post["title"] == "Synthetic"
        assert post["created_at"] == "2024-01-01T00:00:00+00:00"
    else:
        assert "Title: Synthetic" in output
    assert calls == ["POST", "GET"]


@pytest.mark.parametrize(
    "options",
    [{"format": "xml"}, {"max_comment_depth": -2}, {"max_comment_depth": 1.5}],
)
def test_invalid_options_fail_before_fetch(options):
    client = Reddit2Text("id", "secret", "ua", **options)
    client._praw_reddit = Mock()
    with pytest.raises(ValueError):
        client.textualize_post("url")
    client._praw_reddit.submission.assert_not_called()


def test_batch_cannot_overwrite(tmp_path):
    dest = tmp_path / "thread.txt"
    dest.write_text("original")
    client = Reddit2Text("id", "secret", "ua", save_output_to=dest)
    client._praw_reddit = Mock()
    with pytest.raises(ValueError, match="separate"):
        client.textualize_post(["a", "b"])
    client._praw_reddit.submission.assert_not_called()
    assert dest.read_text() == "original"


def test_configuration_precedence(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("REDDIT_USER_AGENT", raising=False)
    monkeypatch.setenv("REDDIT_CLIENT_ID", "env-id")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "env-secret")
    (tmp_path / ".env").write_text(
        "REDDIT_CLIENT_ID=file-id\nREDDIT_CLIENT_SECRET=file-secret\nREDDIT_USER_AGENT=file-agent\n"
    )
    client = Reddit2Text(client_id="explicit")
    assert (client.client_id, client.client_secret, client.user_agent) == (
        "explicit",
        "env-secret",
        "file-agent",
    )
    assert "REDDIT_USER_AGENT" not in os.environ


def test_relational_paths_and_parent_ids(fake_submission, tmp_path):
    folder = tmp_path / "v1.0"
    folder.mkdir()
    client = Reddit2Text(
        "id",
        "secret",
        "ua",
        format="csv_relational",
        save_output_to=folder / "thread",
    )
    client._praw_reddit = Mock()
    client._praw_reddit.submission.return_value = fake_submission
    fake_submission._comments[0].parent = Mock(side_effect=AssertionError)
    client.textualize_post("url")
    assert "c0_0,post,c0,2" in (folder / "thread_comments.csv").read_text()


def test_depth_zero_avoids_comment_expansion(fake_submission, monkeypatch):
    def unexpected(self):
        pytest.fail("Comments accessed at depth zero")

    monkeypatch.setattr(
        type(fake_submission), "comments", property(unexpected)
    )
    client = Reddit2Text("id", "secret", "ua", max_comment_depth=0)
    client._praw_reddit = Mock()
    client._praw_reddit.submission.return_value = fake_submission
    assert "Comments:" not in client.textualize_post("url")
