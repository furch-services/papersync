# Development setup

**Requirements:** Python 3.13, Docker (to build the image)

## Run locally

```bash
git clone https://github.com/furch-services/papersync.git
cd papersync

python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export SECRET_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
export APP_PASSWORD=dev
export APP_ENV=development              # session cookie over plain HTTP
export DATABASE_URL=sqlite:///./data/papersync.db
export LOG_FILE=./logs/app.log          # default /app/logs only exists in the container
mkdir -p data logs

uvicorn app.main:app --reload
```

Open `http://localhost:8000` and log in as `admin` / `dev`. Migrations run on startup.

## Tests

```bash
pytest tests/
pytest tests/ --cov=app --cov-report=term-missing
```

- `tests/unit/` mocks external APIs; `tests/integration/` uses FastAPI's `TestClient`
  with a temporary SQLite database (see `tests/conftest.py`)
- Fixtures: `db` (session), `client` (logged in), `anon_client` (not logged in)
- `tests/integration/test_migrations.py` runs the real Alembic migrations
- Keep coverage above 90%; the SonarQube quality gate requires 80% on new code

## Code style

- Python 3.13, full type hints
- Ruff and Black compatible, line length 100 (see `pyproject.toml`)

```bash
pip install ruff
ruff check app tests migrations
ruff format app tests migrations
```

CI runs `ruff check` and `ruff format --check` and fails on findings.

## Other linters

CI also runs these (workflow `lint.yml`); all of them pass on `main`:

| Tool | Checks | Command |
| --- | --- | --- |
| yamllint | YAML | `uvx yamllint .` |
| hadolint | Dockerfile | `hadolint Dockerfile` |
| djlint | Jinja templates | `uvx djlint . --lint` |
| pymarkdown | Markdown | `uvx --from pymarkdownlnt pymarkdown scan --recurse --respect-gitignore .` |
| Biome | JavaScript, CSS, HTML, SVG | `npx @biomejs/biome lint .` |
| Nu HTML Checker | rendered pages | see below |

The Jinja templates aren't complete HTML documents (layouts, partials, template
expressions), so the HTML validator checks the rendered pages instead:

```bash
python scripts/render_pages.py rendered-html
npx vnu-jar rendered-html/*.html
```

Markdown files are checked with markdownlint (rules in `.markdownlint-cli2.jsonc`):

```bash
npx markdownlint-cli2          # check
npx markdownlint-cli2 --fix    # fix what can be fixed automatically
```

## Docker

```bash
docker build -t papersync:dev .
```

The image must always build; CI builds it for every pull request.

## Documentation

The documentation exists in English (`docs/`, `mkdocs.yml`) and German (`docs-de/`,
`mkdocs.de.yml`). Both use the same file names. **Always update both.**

```bash
pip install -r docs/requirements.txt
mkdocs serve                    # English, live preview at http://127.0.0.1:8000
mkdocs serve -f mkdocs.de.yml   # German
mkdocs build --strict           # what CI runs, also with -f mkdocs.de.yml
```
