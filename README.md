# reddit2text

[![PyPI version](https://img.shields.io/pypi/v/reddit2text)](https://pypi.org/project/reddit2text/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://pypi.org/project/reddit2text/)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

**Turn Reddit threads into readable text and structured data.**

Give `reddit2text` a Reddit post URL and get the original post and its
comment tree as plain text, nested JSON, or CSV. No server to run and no
shared API credentials: just a Python library powered by [PRAW](https://praw.readthedocs.io/).

> [!WARNING]
> **Broken for new users without existing approved API access.** Reddit's
> public Data API is being retired. If you do not already have approved
> credentials, installing this package will not give you access. Existing
> approved apps may still work while their access remains active.
>
> Reddit stopped accepting new public API access requests on October 31,
> 2026. Access for unregistered or non-engaged apps starts being removed
> January 12, 2027, with remaining public API access ending in March 2027.
> See Reddit's [migration announcement](https://www.reddit.com/r/redditdev/comments/1xulk8k/data_api_migration_reminder_register_your_apps/).
>
> This project is in maintenance mode while a supported migration path
> is investigated. Follow [#15: Future Reddit API access](https://github.com/NFeruch/reddit2text/issues/15).
> There is no supported workaround for missing or revoked API access.

## Features

- Export a post and its replies without losing the discussion hierarchy.
- Choose plain text, nested JSON, flat CSV, or two related CSV tables.
- Include original creation timestamps in JSON (since v0.1.1).
- Limit comment depth, process multiple URLs, or save results to disk.
- Run locally using your own approved, read-only Reddit API credentials.

## Installation

Requires Python 3.11 or newer.

```bash
python -m pip install --upgrade reddit2text
```

## Quick start

### 1. Configure credentials

Use your own approved Reddit app. If it is an existing app, review
Reddit's [app registration guidance](https://developers.reddit.com/app-registration).
Registration does not grant others access.

Set the following variables in your shell or a private `.env` file in your
working directory (see [.env.example](.env.example)):

```dotenv
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT="script:your-app:1.0 (by /u/your_username)"
```

Never commit or share your client secret. Constructor arguments override
environment variables, which override `.env` values. Authentication takes
place on the first fetch, not when the client is constructed.

### 2. Convert a thread

```python
from reddit2text import Reddit2Text

url = "https://www.reddit.com/r/Python/comments/1bxmsxd/"
client = Reddit2Text(max_comment_depth=2)
print(client.textualize_post(url))
```

Illustrative output (synthetic data):

```text
Title: What's your favorite Python tool?
Author: example_user
Upvotes: 42

2 Comments:
--------
| commenter_one (10 upvotes): I use pytest for every project.
| | commenter_two (2 upvotes): Same here!
```

## Output formats

| Format | What you get |
| --- | --- |
| `txt` (default) | Readable text with indented replies |
| `json` | JSON string with post metadata and recursively nested comments |
| `csv` | Flat CSV with depth, author, score, and body |
| `csv_relational` | Posts CSV, plus a separate comments CSV when saved |

### JSON

```python
import json

client = Reddit2Text(format="json", max_comment_depth=2)
thread = json.loads(client.textualize_post(url))

print(thread["post"]["created_at"])
print(thread["comments"])  # Comments and nested replies
```

Post and comment `created_at` fields are ISO 8601 UTC strings, such as
`2024-05-28T08:15:00+00:00`. Comments retain their nested structure rather
than being flattened.

### Relational CSV

```python
client = Reddit2Text(format="csv_relational", save_output_to="thread.csv")
client.textualize_post(url)
```

Creates `thread_posts.csv` and `thread_comments.csv`, which can be joined
on `post_id`. A comment's `parent_id` identifies its parent comment, or
the post itself when the comment is top-level.

## Configuration

| Argument | Default | Purpose |
| --- | --- | --- |
| `format` | `"txt"` | Choose the output format. |
| `max_comment_depth` | `None` | `0` skips comments; `1` includes top-level comments; `None` or `-1` includes all available levels. |
| `comment_delim` | `"\|"` | Indentation marker for plain text. |
| `save_output_to` | `None` | Optional file path for exports. |
| `client_id`, `client_secret`, `user_agent` | `None` | Explicit Reddit app credentials (optional when configured in the environment). |

Pass a URL or a list of URLs to `textualize_post()`. A single URL returns
a string (even when supplied as a one-element list); zero or multiple URLs
return a list of strings. Use separate output paths for multiple URLs;
the library rejects a batch with a single save path. Existing output files
are overwritten.

Positive depth limits restrict the output, not necessarily the number of API
requests PRAW makes when expanding comments.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development and publishing
workflow. Offline tests use synthetic fixtures and do not require Reddit
credentials. Bug reports are welcome in [GitHub Issues](https://github.com/NFeruch/reddit2text/issues).

## License and data usage

The code is licensed under [Apache-2.0](LICENSE). Reddit content is subject
to separate rights and [Reddit's Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy).
Only access threads covered by your approval, and obtain separate written
approval for commercial use. Treat exported content as untrusted input;
import CSV columns as text in spreadsheet software.
