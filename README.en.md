# Short URL API

[Português](README.md) | **English**

An API that shortens links, redirects to the original URL and counts clicks. It uses FastAPI, SQLAlchemy and SQLite, and it is a study project.

## Example

Create a link:

```bash
curl -i http://localhost:8000/shorten \
  -H 'Content-Type: application/json' \
  -d '{"url": "https://docs.python.org/3/library/sqlite3.html"}'
```

```
HTTP/1.1 201 Created
content-type: application/json

{"short_url":"http://localhost:8000/gF97D2","original_url":"https://docs.python.org/3/library/sqlite3.html","short_code":"gF97D2"}
```

Codes are random, so use the one you received in place of `gF97D2`.

```bash
# Open the link: 307 redirect, counts one click
curl -i http://localhost:8000/gF97D2

# See the clicks, without adding one
curl http://localhost:8000/links/gF97D2
```

## How to run

With Docker:

```bash
git clone https://github.com/iMathCC/short-url-api.git
cd short-url-api
docker compose up --build
```

The API runs at http://localhost:8000, with Swagger docs at http://localhost:8000/docs. By default, only your own machine can reach it. Links are kept in a Docker volume, so they survive a restart.

Without Docker, using Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

To run the tests, use `pytest`.

## Technical decisions

- **Clicks are counted in the database**, with a single `UPDATE`. The older approach (read, add in Python, save) lost clicks when requests came at the same time.
- **Short codes are unique in the database.** If a new code already exists, the API tries another one, up to 5 times, and then returns 503. Checking before the insert would let two requests pick the same code.
- **Redirects use 307 with `Cache-Control: no-store`.** Browsers do not store the destination, so every visit reaches the API and is counted.

## Limitations

Do not expose this API to the internet as it is:

- There is no authentication. Anyone who can reach the API can create links and see clicks.
- There is no rate limit.
- It only checks that the destination is an `http` or `https` URL, not that it is safe.
- SQLite handles one write at a time, which is fine for small use.

## Use of AI

The fixes made in December 2026 were done with help from an AI assistant (Claude Code).

## License

[MIT](LICENSE)
