# Developing reddit2text

Install Python 3.11+ and [uv](https://docs.astral.sh/uv/). From the repository root:

- `make setup` installs the locked development environment from PyPI.
- `make test` runs offline. No Reddit credentials are needed.
- `make lint` checks Ruff lint, formatting and mypy without editing files.
- `make integration` explicitly runs live tests. Use only with Reddit approval
  covering the test threads. These tests can fetch large comment trees.
  Set the three variables from `.env.example` in your shell or a private
  local `.env` file. Never include credentials or tokens in issues or logs.

On systems without make, run `uv sync --locked --extra dev` and
`uv run --locked --extra dev pytest` for offline tests.

Keep format changes covered by synthetic fixtures in `tests/fixtures`.
Do not commit live Reddit responses.

## Publish a release

Update the version in `pyproject.toml`, run `uv lock`, and merge the
tested release changes into main. The project maintainer must configure
a [PyPI trusted publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)
for `NFeruch/reddit2text`, workflow `publish.yml`, environment `pypi`.
Then run the **Publish to PyPI** workflow from the Actions tab on main.
The publish job receives an ephemeral credential only after the build
and offline checks pass. No PyPI token is stored in the repository.
