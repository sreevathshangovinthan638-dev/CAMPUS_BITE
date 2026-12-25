# CampusBite · PSGCAS

[GitHub Pages](https://sreevathshangovinthan638-dev.github.io/CAMPUS_BITE/) · React frontend with a Render API. Pages publishes on pushes to main.

[Live demo](https://sv638-campus.vercel.app) · [GitHub](https://github.com/sreevathshangovinthan638-dev/CAMPUS_BITE) · Verified on 25 December 2026 at 390 px. Use fictional data only. Allow time for a cold start. [Verification](PROJECT_STATUS.md)

Choose a pickup window, order food and follow its progress with ten-second polling.

![Verified local screen](app/preview.png)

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

## Archived original instructions
# CampusBite — PSGCAS Food Court

A responsive React frontend and Django demo backend for campus food ordering.

## Current flow
College homepage → Order Now → Student / Teacher / Kitchen / Admin → Login or Signup. Student and Teacher accounts continue to food categories, food items, cart, pickup time, UPI payment, bill and order tracking. Kitchen and Admin have separate dashboards.

The supplied campus photograph and CampusBite logo are included. Food category pages use a clean interface with search, Back and Cart controls.

## Run the frontend
Requires Node.js and npm.

```sh
cd CampusBite_PSGCAS/frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open http://127.0.0.1:5173. With VITE_API_URL unset, the app runs using local demo data. Environment templates are included; local environment files are excluded from Git.

```sh
npm run build
npm run preview
node --test tests/receipts.test.js
```

## Bills and UPI
The payment screen displays the supplied UPI QR image and payee details. Card and wallet options are removed. Users enter the displayed amount in their UPI app; the website does not initiate or verify a bank transfer.

Each new bill includes customer name, India-local date/time, food names, quantities, prices, totals, pickup slot and a unique CODE128 barcode. Bills remain pending payment verification. Print / Save PDF is supported.

Receipt history and kitchen barcode lookup are stored in the same browser. A keyboard-style barcode scanner can enter the bill ID into the kitchen search field. Shared cross-device lookup requires backend integration.

## Optional Django demo backend
See [backend setup](CampusBite_PSGCAS/README.md). Configure VITE_API_URL explicitly to connect it. The existing backend authentication is for demonstrations and must be replaced with verified authentication and role permissions before production use.

## Deploy the frontend demo
- Project root: `CampusBite_PSGCAS/frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Leave `VITE_API_URL` unset for a standalone demo.
- Vercel SPA rewrites and Netlify redirects are included.

Install dependencies from the lockfile and generate `dist` during deployment. Generated builds, dependencies, local databases, caches and environment files are not committed.

## Project files
- `CampusBite_PSGCAS/frontend`: app source, assets, receipt tests and deployment configuration.
- `CampusBite_PSGCAS/backend`: Django source and migrations.
- `CampusBite_PSGCAS/design-reference`: supplied reference and 14 extracted panels.
- [Local review notes](CampusBite_PSGCAS/LOCAL_REVIEW.md): implementation notes and manual checks.

This repository includes a personal UPI payment image supplied by the project owner. Payment verification, genuine server authentication, authorization and shared order persistence are required before taking real campus orders.

## Follow-up verification

Staff can set pickup capacities in IST, rename categories and review sales and customers. Occupied slots cannot shrink below reservations. Edge registered a faculty account, searched and filtered food, added dishes with simulated Tamil and English recognition results and downloaded a PDF bill. The microphone was not exercised. The reconcile management command also handles expired Stripe test sessions.
