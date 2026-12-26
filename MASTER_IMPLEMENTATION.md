# CampusBite · PSGCAS · master implementation guide

[Overview](README.md) · [Architecture](#architecture) · [Setup](#local-setup) · [Checks](#checks) · [Release](#release) · [Source map](#source-map)

Choose a pickup window, order food and follow its progress with ten-second polling.

**Reference revision** [36a529b6](https://github.com/sreevathshangovinthan638-dev/CAMPUS_BITE/tree/36a529b61a36dee723fe641b344c7bd7611985ac) · React · Vite · Django REST · PostgreSQL

## Reproduce the reference

Use Git and PowerShell in a new directory. The optional detached checkout reproduces the source before this manual was added. Keep the guide open on main. For active development skip the checkout and create a branch.

```powershell
git clone https://github.com/sreevathshangovinthan638-dev/CAMPUS_BITE.git
cd CAMPUS_BITE
git checkout --detach 36a529b61a36dee723fe641b344c7bd7611985ac
```

Use an isolated environment. Python requirements are not a full dependency lock. Record working versions with `python -m pip freeze`. [Archived CampusBite instructions](LEGACY_INSTRUCTIONS.md) cover the legacy frontend. Keep it separate from the authenticated app.

## Implementation order

1. Separate authenticated student and faculty roles from the legacy UI. Verify priority on the server.
2. Generate future slots and lock both capacity and inventory during checkout. Test two buyers competing for the final seat.
3. Show the owner a signed pickup code. Test invalid, valid and repeated scans. Check microphone recognition separately from mocked speech.

Follow requests from [React](app/main.jsx) through [routing](app/server/urls.py), [authentication](app/core/base.py), [handlers](app/core/views.py) and [models](app/core/models.py).

- Domain models include Food, Order, OrderItem, Booking, Offer, Slot, Coupon, Feedback, Category. Apply migrations in order.
- Use the React request payloads as examples. The workspace dispatches on `action`. Handlers include order, verify, status, bill, rate, book, slot, category, food. Role and project settings restrict availability.
- Request the workspace without credentials and expect HTTP 401. Register a fictional user, log in and repeat with the returned bearer token. Keep tokens out of the repository.

## Local setup

Use Python 3.14 and an isolated environment. From the repository root run the following in PowerShell.

```powershell
cd app
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python -c "import secrets,pathlib; p=pathlib.Path('.privatekey'); p.exists() or p.write_text(secrets.token_hex(48))"
npm ci
python manage.py migrate
python manage.py shell -c "exec(open('seed.py',encoding='utf8').read())"
python manage.py test
npm run build
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8002 --insecure
```

Use Node 24. In another terminal in app run `npm run dev -- --host 127.0.0.1` and visit http://127.0.0.1:5175. The admin site is http://127.0.0.1:8002/admin/. The insecure flag only serves local admin assets during development.

For PostgreSQL create database **campus** and set PGUSER, PGPASSWORD, PGHOST and PGPORT before migrating. Tests need database creation rights. Without PGPASSWORD or the local ignored .privatepg file a fresh checkout uses SQLite for evaluation. Never commit keys, database files or uploaded user material. The API uses POST /api/register, POST /api/login and GET or POST /api/work with a bearer token. Access expires after 45 minutes. Sign in again to continue.


## Walkthrough

Run the seed again if slots have expired. Register as student or faculty. Select a recommended slot and place an order. To verify a faculty member grant core.view_slot in Django admin. One place per multi-seat slot remains reserved. Try Speak in English or Tamil with the six sample dishes.

## Architecture

```mermaid
flowchart LR
  React --> Axios --> DRF --> PostgreSQL
  DRF --> JWT
  Admin --> PostgreSQL
```

## Workflow

```mermaid
flowchart TD
  N0["Menu"] --> N1["Pickup"] --> N2["Capacity check"] --> N3["Kitchen"] --> N4["Collection"]
```

## Design and data

Demo menu, inventory, slots and coupons come from seed.py. Staff use Django admin for records and the React dashboard for order progression. Recommendations use character TF-IDF similarity against previously ordered categories. The QR code defaults to the app origin. Set VITE_MENU_URL before building for a reachable URL. A localhost link only works on the same computer.

Cash works without keys. For sandbox checkout set STRIPE_TEST_KEY in the server environment and RETURN_URL to the frontend origin. Use only test mode. Select Verify payment after returning. The server checks paid status, amount and currency. A cancelled checkout can leave stock reserved. No actual payment credentials or transactions were used.


See [project status](PROJECT_STATUS.md) for verification boundaries and remaining work.

## Follow-up verification

Staff can set pickup capacities in IST, rename categories and review sales and customers. Occupied slots cannot shrink below reservations. Edge registered a faculty account, searched and filtered food, added dishes with simulated Tamil and English recognition results and downloaded a PDF bill. The microphone was not exercised. The reconcile management command also handles expired Stripe test sessions.

## Checks

- [test_checkout_contract](app/core/test_billing.py)
- [test_management](app/core/test_operations.py)
- [test_expiry_once](app/core/test_operations.py)
- [test_order](app/core/tests.py)
- [test_register](app/core/tests.py)
- [test_service](app/core/tests.py)
- [test_refresh_expired_slots_without_duplicates](app/core/tests.py)

**Recorded checks** — Role restrictions, capacity reservation and verified priority, billing, staff progression, order ownership and mocked checkout. Edge selected a pickup slot and placed an order.

**Public smoke test** — Faculty signup, simulated Tamil and English speech, slot selection, order and PDF bill. Repeat at 390 px and compare [desktop](app/preview.png) and [mobile](app/mobile.png) previews. Record the commit, inputs, expected output and actual result.

**Limitations and open checks** — Physical Tamil and English speech recognition, queue-time field measurements, legacy UI parity and migration of historical records. The authenticated UI runs separately from the legacy interface.

## Release

1. Run the local tests above. [Application CI](.github/workflows/verify-app.yml) and [Pages](.github/workflows/pages.yml) run independently. A successful static deployment alone cannot verify the backend.
2. Build with npm ci and the repository base path in [pages.yml](.github/workflows/pages.yml). For a fork change the base path, VITE_API_URL and menu URL where present. Update allowed origins in Django. Verify /healthz and sign-in.
3. Follow [deployment settings](DEPLOYMENT.md). Replace original account names and service addresses in a fork. Keep secrets outside Git and use fictional inputs only.
4. Open [the demo](https://sreevathshangovinthan638-dev.github.io/CAMPUS_BITE/) and repeat the walkthrough. If a release fails, redeploy the last passing revision and compatible configuration. Back up data before migrations. Code rollback alone cannot undo database changes.

## Storage and migration

Cloudflare D1 `sv638-campus` contains a 25 December 2026 snapshot of 126 rows from Render PostgreSQL excluding active sessions. It does not receive live writes. Recreate locally without production data or cloud credentials.

Keep PostgreSQL active until a replacement supports access controls, atomic writes and concurrency. Compare a separate copy and reconcile new writes at cutover.

## Troubleshooting

For a blank page check the repository base path and JS response. For failed login check the API origin, CORS, migrations and token age. For missing demo data check the selected database.

## Source map

Keep the following tracked files in their relative locations.

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/verify-app.yml](.github/workflows/verify-app.yml)
- [app/.dockerignore](app/.dockerignore)
- [app/.gitignore](app/.gitignore)
- [app/.vercelignore](app/.vercelignore)
- [app/Dockerfile](app/Dockerfile)
- [app/core/__init__.py](app/core/__init__.py)
- [app/core/admin.py](app/core/admin.py)
- [app/core/apps.py](app/core/apps.py)
- [app/core/base.py](app/core/base.py)
- [app/core/management/commands/reconcile.py](app/core/management/commands/reconcile.py)
- [app/core/migrations/0001_initial.py](app/core/migrations/0001_initial.py)
- [app/core/migrations/__init__.py](app/core/migrations/__init__.py)
- [app/core/models.py](app/core/models.py)
- [app/core/test_billing.py](app/core/test_billing.py)
- [app/core/test_operations.py](app/core/test_operations.py)
- [app/core/tests.py](app/core/tests.py)
- [app/core/views.py](app/core/views.py)
- [app/index.html](app/index.html)
- [app/main.jsx](app/main.jsx)
- [app/manage.py](app/manage.py)
- [app/package-lock.json](app/package-lock.json)
- [app/package.json](app/package.json)
- [app/requirements.txt](app/requirements.txt)
- [app/seed.py](app/seed.py)
- [app/server/__init__.py](app/server/__init__.py)
- [app/server/asgi.py](app/server/asgi.py)
- [app/server/settings.py](app/server/settings.py)
- [app/server/urls.py](app/server/urls.py)
- [app/server/wsgi.py](app/server/wsgi.py)
- [app/start.sh](app/start.sh)
- [app/theme.css](app/theme.css)
- [app/vercel.json](app/vercel.json)
- [app/vite.config.js](app/vite.config.js)
