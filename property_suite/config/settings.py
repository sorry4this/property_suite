# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Single point of access for every client-specific value.

Nothing in this app hardcodes an item code, an account, a folder name or a
threshold - it all comes from `Property Suite Settings` so the same code can be
installed for any client.
"""

import frappe

DEFAULTS = {
	"alert_window_days": 120,
	"expiring_soon_days": 30,
	"snooze_days": 30,
	"enable_bell_alerts": 1,
	"enable_login_popup": 1,
	"maintenance_folder_name": "",
	"rent_item_code": "",
	"rent_uom": "",
	"rent_income_account": "",
	"contract_rent_field": "",
	"invoice_due_days": 7,
	"excluded_floors": "",
	"unassigned_floor_label": "Unassigned",
}


def get_settings():
	"""Cached settings document, falling back to sane defaults."""
	doc = frappe.get_cached_doc("Property Suite Settings")
	for key, fallback in DEFAULTS.items():
		if doc.get(key) in (None, ""):
			doc.set(key, fallback)
	return doc


def excluded_floors():
	raw = get_settings().excluded_floors or ""
	return [line.strip() for line in raw.splitlines() if line.strip()]


def quick_access_folders():
	"""List of {folder_path, label} configured for the dashboard card."""
	rows = []
	for row in get_settings().get("quick_access_folders") or []:
		if not row.folder_path:
			continue
		rows.append(
			{
				"folder_path": row.folder_path,
				"label": row.label or row.folder_path.rsplit("/", 1)[-1],
			}
		)
	return rows
