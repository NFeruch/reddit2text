"""Render a thread in traversal order without making Reddit requests."""

import csv
import io
import json
from collections.abc import Iterable

from .models import Comment, CommentDict, PostData, ThreadJson


def text(
    post: PostData,
    comments: Iterable[Comment],
    delimiter: str,
    include_comments: bool,
) -> str:
    parts = [
        f"Title: {post['title']}\nAuthor: {post['author']}\nUpvotes: {post['upvotes']}\n"
    ]
    if post["selftext"]:
        parts.append(f"Body text: {post['selftext']}\n")
    if include_comments:
        parts.append(f"\n{post['num_comments']} Comments:\n--------\n")
    for c in comments:
        prefix = (delimiter + " ") * c.depth
        votes = "upvotes" if c.score >= 0 else "downvotes"
        parts.append(f"{prefix}{c.author} ({c.score} {votes}): {c.body}\n")
    return "".join(parts)


def nested_json(post: PostData, comments: Iterable[Comment]) -> str:
    thread: ThreadJson = {"post": post, "comments": []}
    # Each level holds the siblings at that depth. Drop completed branches.
    levels = [thread["comments"]]
    for c in comments:
        del levels[c.depth :]
        node: CommentDict = {
            "author": c.author,
            "score": c.score,
            "body": c.body,
            "created_at": c.created_at,
            "replies": [],
        }
        levels[-1].append(node)
        levels.append(node["replies"])
    return json.dumps(thread, indent=2)


def flat_csv(post: PostData, comments: Iterable[Comment]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(("depth", "author", "score", "body"))
    body = f"{post['title']} {post['selftext']}".strip()
    writer.writerow((0, post["author"], post["upvotes"], body))
    writer.writerows((c.depth, c.author, c.score, c.body) for c in comments)
    return buf.getvalue()


def relational_csv(
    post_id: str, post: PostData, comments: Iterable[Comment]
) -> tuple[str, str]:
    posts = io.StringIO()
    writer = csv.writer(posts)
    writer.writerow(
        ("post_id", "title", "author", "upvotes", "selftext", "num_comments")
    )
    writer.writerow(
        (
            post_id,
            post["title"],
            post["author"],
            post["upvotes"],
            post["selftext"],
            post["num_comments"],
        )
    )
    replies = io.StringIO()
    writer = csv.writer(replies)
    writer.writerow(
        (
            "comment_id",
            "post_id",
            "parent_id",
            "depth",
            "author",
            "score",
            "body",
        )
    )
    writer.writerows(
        (c.id, post_id, c.parent_id, c.depth, c.author, c.score, c.body)
        for c in comments
    )
    return posts.getvalue(), replies.getvalue()
