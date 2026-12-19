# reddit2text

Convert a Reddit discussion into readable text, nested JSON, or CSV.
The library runs locally and uses PRAW for read-only requests. It does
not provide shared credentials or a hosted service.

## Access and installation

Reddit requires explicit approval for external API use. Check the
[Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy)
before fetching, storing, sharing, or processing content. Registering an
[existing app](https://developers.reddit.com/app-registration) does not
grant other users access. Reddit has announced the end of remaining public
API access in March 2027. Commercial use requires separate written approval.

These examples require version 0.1.0 or newer and Python 3.11 or newer.
Install from [PyPI](https://pypi.org/project/reddit2text/) with
`python -m pip install --upgrade reddit2text`, or install from this checkout
using `python -m pip install .`. For development, see
[CONTRIBUTING.md](CONTRIBUTING.md).

Use your own approved app. Set `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`,
and `REDDIT_USER_AGENT` in the environment or a private `.env` in the
working directory. See [.env.example](.env.example). Use a descriptive
user agent such as `script:your-tool:1.0 (by /u/your_username)`.
Explicit constructor arguments take precedence over environment variables,
which take precedence over the file. Never share your client secret.

## Convert a thread

```python
from reddit2text import Reddit2Text

url = "https://www.reddit.com/r/Python/comments/1bxmsxd/"
client = Reddit2Text(format="txt", max_comment_depth=2)
print(client.textualize_post(url))
```

The first fetch authenticates with Reddit. A successful client constructor
alone does not confirm access. Use only URLs covered by your approval.

| format | Return value for one URL |
| --- | --- |
| txt (default) | Post followed by indented comments with authors and scores |
| json | JSON string containing the post and nested replies |
| csv | CSV string with depth, author, score and body. The post is at depth zero. |
| csv_relational | Posts CSV string. Set save_output_to to also obtain the comments file. |

Starting with 0.1.1, JSON posts and comments include a `created_at` field
with their original creation time as an ISO 8601 UTC string (for example,
`2024-05-28T08:15:00+00:00`). Text and CSV formats are unchanged.

`max_comment_depth=0` skips comment expansion. A value of 1 includes
top-level comments. The default (`None`) and -1 include all available
levels. Positive limits restrict output depth. PRAW can still make many
requests to expand a large thread. Set `comment_delim` to change the text
indentation marker (default `|`).

Pass a list of URLs to process them in order. One URL returns a string,
even in a one-item list. Zero or multiple URLs return a list of strings.

## Save results

```python
client = Reddit2Text(format="csv_relational", save_output_to="thread.csv")
posts_csv = client.textualize_post(url)
```

This writes `thread_posts.csv` and `thread_comments.csv`. Join on
`post_id`. A comment's `parent_id` points to its parent comment or,
for a top-level comment, the post. Other formats write one UTF-8 file
at the specified path. Existing files are replaced. Multiple URLs with
one output path raise ValueError before fetching. Use one path per URL.

Treat exported text as untrusted input. Import CSV columns as text in
spreadsheet software to avoid interpreting user content as formulas.

## License

[Apache License 2.0](LICENSE) covers the code. Reddit content is subject
to separate rights and terms.
