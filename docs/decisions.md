# Decisions

- **Modular monolith.** One FastAPI app, one React app, one PostgreSQL database.
  Modules have clear boundaries and can be split later if needed.
- **Locations are data.** Restaurants and production kitchens are rows, not code, so adding
  one needs no deployment.
- **Inventory is an append-only ledger.** Stock changes are recorded as movements with lot
  numbers and best-before dates, and quantities are derived from them. Finished goods are
  allocated first-expiry-first-out and deducted at dispatch, not when an order is submitted.
- **Orders belong to exactly one production kitchen.** Products belong to one kitchen.
- **No cut-off times.** Kitchens see current demand against current stock at all times;
  late changes after allocation are flagged, not blocked.
- **Permissions are enforced in the backend.** The interface only hides what a role cannot use.
- **Readiness vs liveness.** `/health` and `/ready` are separate so hosting tools can tell a
  dead process from a missing database.
- **Dependencies are pinned** in `backend/requirements.lock` and `frontend/package-lock.json`.

## To resolve before real data is used

- Data protection responsibilities and lawful basis for employee, schedule and salary data.
- Works council involvement, if the company has one.
- Hosting, backups and support responsibilities.