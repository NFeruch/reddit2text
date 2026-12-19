"""Type definitions for Reddit thread and comment structures."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypedDict


class PostData(TypedDict):
    """Top-level post (submission) fields."""

    title: str
    author: str
    upvotes: int
    selftext: str
    num_comments: int
    created_at: str


class CommentDict(TypedDict):
    """
    Recursive comment: each comment has a list of replies with the same shape.
    No 'depth' field; structure is implied by nesting.
    """

    author: str
    score: int
    body: str
    replies: list["CommentDict"]
    created_at: str


class ThreadJson(TypedDict):
    """Full JSON output for a single thread (post + nested comments)."""

    post: PostData
    comments: list[CommentDict]


@dataclass(frozen=True, slots=True)
class Comment:
    id: str
    parent_id: str
    depth: int
    author: str
    score: int
    body: str
    created_at: str
