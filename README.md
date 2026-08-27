# Property Suite

Property, rental and maintenance-contract extensions for **ERPNext v15**.

This app packages a complete property-management customisation layer as code, so
it can be deployed for a new client on a fresh server. **It ships no client
data** — no companies, contracts, properties, customers, users or credentials.
Everything client-specific is a setting you fill in after install.

## Requirements

- Frappe / ERPNext **v15**
- [`utility_billing`](https://github.com/navariltd/utility-billing) — provides
  `Utility Property`, `Contract Utility Property Item` and the rental doctypes

## Install

```bash
bench get-app https://github.com/sorry4this/property_suite.git
bench --site SITE_NAME install-app property_suite
bench --site SITE_NAME migrate
bench build --app property_suite
```

Then open **Property Suite Settings** and fill in the client's values.

## Configuration

Everything that differs between clients lives in the `Property Suite Settings`
single doctype. Nothing is hardcoded.

| Setting | Purpose |
| --- | --- |
| Alert Window (days) | How far ahead to look for expiring contracts. Default 120. |
| Expiring Soon Threshold | Days before expiry a maintenance contract is flagged. Default 30. |
| Snooze Duration | How long "remind me later" hides a popup. Default 30. |
| Enable Daily Bell Notifications | Turns the nightly notification job on/off. |
| Enable Login Popup | Turns the desk popup on/off. |
| Attachment Folder Name | Maintenance Contract attachments are filed here. Blank disables routing. |
| Rent Item / UOM / Income Account | Used to build rental Sales Invoices. Blank disables auto-fill. |
| Contract Rent Field | Fieldname holding the rent value on Contract. Defaults to the shipped `custom_rent_amount`. |
| Invoice Due Days | Due-date offset for contract invoices. 0 disables. |
| Quick Access Folders | Folders shown on the dashboard card. |
| Excluded Floors / Unassigned Label | Floor availability reporting. |

## What's included

**DocTypes** — `Maintenance Contract`, `Contract Alert Dismissal`,
`Property Suite Settings`, `Property Suite Folder`.

**Expiry alerts** — rental and maintenance contracts share one pipeline:

- A nightly job writes bell notifications for every enabled desk user.
- A desk popup surfaces them on login, with three choices: dismiss permanently,
  snooze for a month, or remind me next login.
- Dismissals are stored per user and keyed on **contract + end date**, so
  renewing a contract deliberately brings the alert back.
- Dashboard blocks always show the full list — dismissals only quiet the popup.

**Reports** (Script Reports) — `Floor Availability`, `Rent Receivables`.

**Dashboard blocks** — expiry panels, folder quick access, floor availability.

**Workspace** — `Property Suite`, wiring the blocks, shortcuts and reports.

**Automation** — property status sync from contracts, maintenance status
refresh, contract party-name propagation, contract-invoice due dates,
file-folder routing, public-by-default attachments.

**Fixtures** — 6 roles, 35 domain custom fields, 76 property setters, 5 custom
HTML blocks, 1 notification (shipped disabled).

## Design notes

- **No Server Scripts or Client Scripts.** Everything that was built in the GUI
  is real Python and JavaScript here, wired through `hooks.py`. No `safe_exec`
  restrictions, and the whole thing is reviewable in git.
- **Permission-independent alerts.** Expiry data is served by whitelisted API
  methods rather than client-side queries, so users without read access on
  `Contract` / `Maintenance Contract` still get warned — without widening
  DocPerms just to make a widget render.
- **English throughout.** The original deployment was Arabic; source is English
  with `__()` wrappers, and Arabic ships as a translation file (`translations/ar.csv`).
- **Scope.** Custom fields and property setters are limited to the
  property/rental domain. ERPNext setup-wizard cosmetics (barcode/`in_words`/
  rounded-total visibility) are deliberately excluded — a new client sets those
  themselves.

## Licence

MIT
