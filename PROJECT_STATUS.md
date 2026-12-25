# CampusBite · PSGCAS · local validation

**In progress.** [GitHub](https://github.com/sreevathshangovinthan638-dev/CAMPUS_BITE) · Local execution only · Hosted deployment pending.

Recovered the original CAMPUS_BITE repository. The independent authenticated app is under app. CampusBite_PSGCAS retains the legacy UI, kitchen and UPI simulation. Never expose its demo role headers to real users.

## Evidence

6 automated test methods passed locally. PostgreSQL 18 and Vite production build passed. [Browser capture](app/preview.png).

Role restrictions, capacity reservation and verified priority, billing, staff progression, order ownership and mocked checkout. Edge selected a pickup slot and placed an order.

## Remaining verification and limitations

Physical Tamil and English speech recognition, queue-time field measurements, legacy UI parity and migration of historical records. The authenticated UI runs separately from the legacy interface. Treat any feature outside the listed checks as unverified. GitHub Actions is configured separately from local validation.

## Resume description

Implemented capacity-aware campus preordering with authenticated roles, verified faculty priority and digital billing in the original CampusBite repository.

## Follow-up verification

Staff can set pickup capacities in IST, rename categories and review sales and customers. Occupied slots cannot shrink below reservations. Edge registered a faculty account, searched and filtered food, added dishes with simulated Tamil and English recognition results and downloaded a PDF bill. The microphone was not exercised. The reconcile management command also handles expired Stripe test sessions.

## Deployment preparation

[Hosting guide](DEPLOYMENT.md) · Local 390 px browser workflow passed. Cloud verification is tracked separately.
