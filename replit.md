# Workspace

## Overview

pnpm workspace monorepo using TypeScript, with a standalone Flask flight booking application added at the project root.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)
- **Flask app**: Flight booking validation, seat allocation, CSV reports, PDF e-tickets, and SMTP email support

## Key Commands

- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- `pnpm --filter @workspace/api-server run dev` — run API server locally
- `python main.py` — run the Flask flight booking app
- `pytest` — run Python unit tests for the flight booking engine from the terminal

## Flask Flight Booking App

- `main.py` serves the Flask UI.
- `flight_engine.py` processes `attached_assets/flights_1776678323447.csv` and `attached_assets/flight_bookings_1776678323446.csv`.
- `ticket_service.py` creates downloadable PDF e-tickets and sends them by SMTP when `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, and `SMTP_FROM` are configured.
- Generated CSV reports are written to `outputs/booking_status_report.csv` and `outputs/flight_seat_summary.csv`.
- Unit tests live in `tests/test_flight_engine.py`.

See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details.
