"""Read Reddit submissions with PRAW and export their discussions."""

import os
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal, get_args, overload

import praw
from dotenv import dotenv_values
from praw.models import MoreComments, Submission

from . import formats
from .models import Comment, PostData

Format = Literal["txt", "json", "csv", "csv_relational"]
_NEWLINES = re.compile(r"\n+")


def _comments(thread: Submission, limit: int | None) -> Iterator[Comment]:
    """Walk the tree once, carrying parent IDs to avoid parent lookups."""
    if limit == 0:
        return
    forest = thread.comments
    forest.replace_more(limit=None)
    stack = [(item, thread.id, 1) for item in reversed(list(forest))]
    while stack:
        item, parent_id, depth = stack.pop()
        if isinstance(item, MoreComments):
            continue
        yield Comment(
            item.id,
            parent_id,
            depth,
            item.author.name if item.author else "[deleted]",
            item.score,
            _NEWLINES.sub(" ", item.body),
            datetime.fromtimestamp(item.created_utc, UTC).isoformat(),
        )
        if limit is None or limit == -1 or depth < limit:
            stack.extend(
                (reply, item.id, depth + 1)
                for reply in reversed(list(item.replies))
            )


class Reddit2Text:
    """Convert public threads using caller-supplied Reddit app credentials."""

    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
        user_agent: str | None = None,
        *,
        format: Format = "txt",
        max_comment_depth: int | None = None,
        comment_delim: str = "|",
        save_output_to: str | Path | None = None,
    ) -> None:
        config = (
            dotenv_values(".env")
            if not all((client_id, client_secret, user_agent))
            else {}
        )
        self.client_id = (
            client_id
            or os.getenv("REDDIT_CLIENT_ID")
            or config.get("REDDIT_CLIENT_ID")
        )
        self.client_secret = (
            client_secret
            or os.getenv("REDDIT_CLIENT_SECRET")
            or config.get("REDDIT_CLIENT_SECRET")
        )
        self.user_agent = (
            user_agent
            or os.getenv("REDDIT_USER_AGENT")
            or config.get("REDDIT_USER_AGENT")
        )
        if not all((self.client_id, self.client_secret, self.user_agent)):
            raise ValueError(
                "Please provide client_id, client_secret, and user_agent"
            )
        self.format = format
        self.max_comment_depth = max_comment_depth
        self.comment_delim = comment_delim
        self.save_output_to = save_output_to
        self._praw_reddit = praw.Reddit(
            client_id=self.client_id,
            client_secret=self.client_secret,
            user_agent=self.user_agent,
            check_for_updates=False,
        )
        self._praw_reddit.read_only = True

    @overload
    def textualize_post(self, urls: str) -> str: ...
    @overload
    def textualize_post(self, urls: list[str]) -> str | list[str]: ...

    def textualize_post(self, urls: str | list[str]) -> str | list[str]:
        """Return a string for one URL and a list for zero or multiple URLs."""
        if self.format not in get_args(Format):
            raise ValueError(f"Unsupported format: {self.format!r}")
        depth = self.max_comment_depth
        if depth is not None and (type(depth) is not int or depth < -1):
            raise ValueError(
                "max_comment_depth must be None, -1 or a nonnegative integer"
            )
        if isinstance(urls, str):
            urls = [urls]
        if self.save_output_to and len(urls) > 1:
            raise ValueError("Use a separate output path for each URL")
        results = [self._convert(url) for url in urls]
        return results[0] if len(results) == 1 else results

    def _convert(self, url: str) -> str:
        thread = self._praw_reddit.submission(url=url)
        post: PostData = {
            "title": thread.title,
            "author": thread.author.name if thread.author else "deleted",
            "upvotes": thread.score,
            "selftext": _NEWLINES.sub(" ", thread.selftext),
            "num_comments": thread.num_comments,
            "created_at": datetime.fromtimestamp(
                thread.created_utc, UTC
            ).isoformat(),
        }
        self.post_data = post
        comments = _comments(thread, self.max_comment_depth)
        path = Path(self.save_output_to) if self.save_output_to else None
        if self.format == "csv_relational":
            posts, replies = formats.relational_csv(thread.id, post, comments)
            if path:
                path.with_name(path.stem + "_posts.csv").write_text(
                    posts, encoding="utf-8", newline=""
                )
                path.with_name(path.stem + "_comments.csv").write_text(
                    replies, encoding="utf-8", newline=""
                )
            return posts
        if self.format == "json":
            output = formats.nested_json(post, comments)
        elif self.format == "csv":
            output = formats.flat_csv(post, comments)
        else:
            output = formats.text(
                post, comments, self.comment_delim, self.max_comment_depth != 0
            )
        if path:
            path.write_text(output, encoding="utf-8", newline="")
        return output
