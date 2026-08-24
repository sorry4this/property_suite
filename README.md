# Property Suite

Property, rental and maintenance-contract extensions for [ERPNext](https://erpnext.com) v15.

This app packages a working ERPNext property-management customisation as installable
code. It ships **structure only** — no contracts, properties, companies, accounts or
any other client data. Everything client-specific lives in a single settings page.

## What it provides

**Maintenance Contract** — track maintenance and warranty agreements with a supplier
(company, contact, phone, email, start/end dates, attachment, notes). Status is derived
from the end date on every save and refreshed nightly: `Active` → `Expiring Soon` → `Expired`.

**Contract expiry alerts** — one pipeline covering both rental `Contract` records and
`Maintenance Contract`:

- a **daily notification** to every enabled desk user, for contracts inside the alert window
- a **login popup** listing what is due, with three responses: *noted, don't show again*,
  *remind me in a month*, and *remind me later*
- two **dashboard blocks** showing the full list, which deliberately ignore dismissals

Dismissals are stored per user in `Contract Alert Dismissal` and are keyed on
**contract + end date**. Renewing a contract moves its end date, so the alert
deliberately returns even after a permanent dismissal.

**Dashboard blocks** — quick-access file folders with counts and inline upload, and a
unit-availability-by-floor table.

**Property/contract automation** — tenant name mirrored onto linked properties, nightly
property-status sync from contracts, due dates on contract-linked invoices, and a set of
form tweaks (property picker filtered to available units, contract date propagation,
expiry banner).

### Reading contracts without read permission

The popup and the dashboard blocks read through whitelisted endpoints in `api.py` that
query with elevated rights and return a narrow projection (name, party, end date, days
left). This is deliberate: staff who should be *warned* about an expiry often should not
have read access to the contract records themselves. Widening DocType permissions just to
make a dashboard widget render would leak amounts and attachments.

## Requirements

- Frappe / ERPNext v15
- The property and rental features expect [utility-billing](https://github.com/navariltd/utility-billing).
  The app degrades gracefully without it: anything touching `Utility Property` or
  `Contract Utility Property Item` checks the table exists first.

## Install

```bash
bench get-app https://github.com/YOUR_ORG/property_suite.git
bench --site YOUR_SITE install-app property_suite
bench --site YOUR_SITE migrate
bench build --app property_suite
```

## Configure

Everything client-specific is in **Property Suite Settings** (search it in the awesomebar).
Nothing below has a hardcoded value in the code:

| Setting | Purpose |
|---|---|
| Alert Window (days) | How far ahead to look for expiring contracts. Default 120. |
| Expiring Soon Threshold | When a maintenance contract flips to `Expiring Soon`. Default 30. |
| Snooze Duration | How long "remind me in a month" hides a popup. Default 30. |
| Enable Daily Bell Notifications | Turns the scheduled notifications on/off. |
| Enable Login Popup | Turns the popup on/off. |
| Attachment Folder Name | File folder that Maintenance Contract attachments are filed into. Blank disables routing. |
| Rent Item / Rent UOM / Rent Income Account | Used to build the rent line when a Contract is picked on a Sales Invoice. Blank disables auto-fill. |
| Contract Rent Field | Fieldname on `Contract` holding the rent amount — typically a custom field, so the name differs per deployment. |
| Invoice Due Days | Due-date offset for contract-linked invoices. 0 disables. |
| Quick Access Folders | Folders shown on the dashboard card, with labels. |
| Excluded Floors / Unassigned Floor Label | Floor availability presentation. |

Create the file folders you reference under **Home** in the File manager, or:

```bash
bench --site YOUR_SITE execute property_suite.install.ensure_folder --kwargs "{'folder_name': 'Maintenance Contracts'}"
```

## Language

Source strings are English and everything user-facing goes through `__()` / `frappe._()`.
An Arabic translation ships in `property_suite/translations/ar.csv` — the deployment this
was extracted from runs in Arabic. Add another `<lang>.csv` for a different language;
no code changes are needed.

## Layout

```
property_suite/
├── hooks.py                     scheduler_events, doc_events, doctype_js, fixtures
├── api.py                       whitelisted endpoints (popup, dismissals, dashboard blocks)
├── tasks.py                     nightly jobs
├── install.py                   after_install
├── config/settings.py           single access point for every client-specific value
├── contracts/
│   ├── alerts.py                shared expiry logic for both contract kinds
│   └── events.py                document event handlers
├── property_suite/doctype/      Maintenance Contract, Contract Alert Dismissal,
│                                Property Suite Settings, Property Suite Folder
├── public/js/                   desk popup + per-doctype form scripts
├── fixtures/                    Custom HTML Blocks, Roles
└── translations/ar.csv
```

## Notes for anyone porting an existing site

- **Server Scripts and Client Scripts are not used.** Everything that lived in the UI as a
  script record is real code here: scheduler jobs in `tasks.py`, document events in
  `contracts/events.py`, endpoints in `api.py`, form scripts in `public/js`. If you are
  migrating an existing site, disable the equivalent script records or they will run twice.
- **Do not force `is_private = 0` on File in a `before_insert` hook.** The controller has
  already written to `/private/files/` by then and the upload fails with "The File URL
  you've entered is incorrect". Set `make_attachments_public` on the DocType instead —
  `Maintenance Contract` does.
- **A Workspace custom block needs a row in the workspace's `custom_blocks` child table**,
  not just an entry in its `content` JSON. Without it the block silently renders nothing.

## Not included

Workspaces are not shipped as fixtures. The source deployment's dashboards were built
around one client's Arabic layout, charts and number cards, and importing them would
overwrite an existing site's workspaces. Build the workspace on the target site and add
the blocks above to it. See the third note in the section above.

## License

MIT
