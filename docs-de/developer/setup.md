# Entwicklungsumgebung

**Voraussetzungen:** Python 3.13, Docker (zum Bauen des Images)

## Lokal starten

```bash
git clone https://github.com/furch-services/papersync.git
cd papersync

python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export SECRET_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
export APP_PASSWORD=dev
export APP_ENV=development              # Sitzungs-Cookie über reines HTTP
export DATABASE_URL=sqlite:///./data/papersync.db
export LOG_FILE=./logs/app.log          # Standard /app/logs gibt es nur im Container
mkdir -p data logs

uvicorn app.main:app --reload
```

Öffnen Sie `http://localhost:8000` und melden Sie sich als `admin` / `dev` an. Die Migrationen
laufen beim Start.

## Tests

```bash
pytest tests/
pytest tests/ --cov=app --cov-report=term-missing
```

- `tests/unit/` mockt externe APIs; `tests/integration/` nutzt den `TestClient` von FastAPI
  mit einer temporären SQLite-Datenbank (siehe `tests/conftest.py`)
- Fixtures: `db` (Session), `client` (angemeldet), `anon_client` (nicht angemeldet)
- `tests/integration/test_migrations.py` führt die echten Alembic-Migrationen aus
- Halten Sie die Abdeckung über 90 %; das SonarQube-Quality-Gate verlangt 80 % auf neuem Code

## Code-Stil

- Python 3.13, vollständige Typannotationen
- Kompatibel mit Ruff und Black, Zeilenlänge 100 (siehe `pyproject.toml`)

```bash
pip install ruff
ruff check app tests migrations
ruff format app tests migrations
```

Die CI führt `ruff check` und `ruff format --check` aus und schlägt bei Befunden fehl.

## Weitere Linter

Die CI führt außerdem diese aus (Workflow `lint.yml`); auf `main` sind alle sauber:

| Werkzeug | Prüft | Befehl |
| --- | --- | --- |
| yamllint | YAML | `uvx yamllint .` |
| hadolint | Dockerfile | `hadolint Dockerfile` |
| djlint | Jinja-Templates | `uvx djlint . --lint` |
| pymarkdown | Markdown | `uvx --from pymarkdownlnt pymarkdown scan --recurse --respect-gitignore .` |
| Biome | JavaScript, CSS, HTML, SVG | `npx @biomejs/biome lint .` |
| Nu HTML Checker | gerenderte Seiten | siehe unten |

Die Jinja-Templates sind keine vollständigen HTML-Dokumente (Layouts, Teil-Templates,
Template-Ausdrücke). Der HTML-Validator prüft deshalb die gerenderten Seiten:

```bash
python scripts/render_pages.py rendered-html
npx vnu-jar rendered-html/*.html
```

Markdown-Dateien prüft markdownlint (Regeln in `.markdownlint-cli2.jsonc`):

```bash
npx markdownlint-cli2          # prüfen
npx markdownlint-cli2 --fix    # automatisch Behebbares korrigieren
```

## Docker

```bash
docker build -t papersync:dev .
```

Das Image muss immer baubar sein; die CI baut es für jeden Pull Request.

## Dokumentation

Die Dokumentation gibt es auf Englisch (`docs/`, `mkdocs.yml`) und Deutsch (`docs-de/`,
`mkdocs.de.yml`). Beide Fassungen haben dieselben Dateinamen. **Ändern Sie immer beide.**

```bash
pip install -r docs/requirements.txt
mkdocs serve                          # Englisch, Vorschau unter http://127.0.0.1:8000
mkdocs serve -f mkdocs.de.yml         # Deutsch
mkdocs build --strict                 # wie in der CI, ebenso mit -f mkdocs.de.yml
```
