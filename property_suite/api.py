# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Whitelisted endpoints used by the desk popup and the dashboard blocks.

These deliberately read with elevated rights and return a narrow projection, so
users who lack read access on Contract / Maintenance Contract still get warned
about expiries without being granted access to the records themselves.
"""

import json

import frappe
from frappe.utils import add_days, nowdate

from property_suite.config.settings import excluded_floors, get_settings, quick_access_folders
from property_suite.contracts import alerts


@frappe.whitelist()
def expiring_contracts():
	"""Every expiring contract, each flagged with whether this user has dismissed it."""
	return {"contracts": alerts.get_expiring_contracts(frappe.session.user)}


@frappe.whitelist()
def dismiss_contract_alerts(mode, items):
	"""Record a popup dismissal.

	mode: "permanent" (never again for this end date), "month" (snooze), or
	anything else - notably "later" - which records nothing.
	"""
	if isinstance(items, str):
		items = json.loads(items or "[]")

	if mode == "month":
		snooze_until = add_days(nowdate(), get_settings().snooze_days)
	elif mode == "permanent":
		snooze_until = None
	else:
		return {"dismissed": 0, "mode": mode}

	user = frappe.session.user
	count = 0
	for item in items:
		doctype = item.get("dt")
		name = item.get("name")
		end_date = item.get("end_date")
		if not (doctype and name and end_date):
			continue
		if doctype not in (alerts.RENTAL, alerts.MAINTENANCE):
			continue

		existing = frappe.db.exists(
			alerts.DISMISSAL,
			{"user": user, "ref_doctype": doctype, "ref_name": name, "ref_end_date": end_date},
		)
		if existing:
			doc = frappe.get_doc(alerts.DISMISSAL, existing)
			doc.snooze_until = snooze_until
			doc.save(ignore_permissions=True)
		else:
			frappe.get_doc(
				{
					"doctype": alerts.DISMISSAL,
					"user": user,
					"ref_doctype": doctype,
					"ref_name": name,
					"ref_end_date": end_date,
					"snooze_until": snooze_until,
				}
			).insert(ignore_permissions=True)
		count += 1

	return {"dismissed": count, "mode": mode}


@frappe.whitelist()
def folder_file_counts():
	"""File counts for the dashboard quick-access card. Folders come from settings."""
	out = []
	for folder in quick_access_folders():
		out.append(
			{
				"folder_path": folder["folder_path"],
				"label": folder["label"],
				"count": frappe.db.count("File", {"folder": folder["folder_path"], "is_folder": 0}),
			}
		)
	return out


@frappe.whitelist()
def floor_availability_data():
	"""Occupied / available counts per floor, for the dashboard block."""
	if not frappe.db.table_exists("Utility Property"):
		return {}

	settings = get_settings()
	skip = set(excluded_floors())
	unassigned = settings.unassigned_floor_label

	properties = frappe.get_all(
		"Utility Property",
		filters={"is_group": 0},
		fields=["name", "floor_level", "status"],
		ignore_permissions=True,
	)

	inactive_contracts = frappe.get_all(
		"Contract", filters={"status": "Inactive", "docstatus": 1}, pluck="name", ignore_permissions=True
	)
	inactive_props = set()
	if inactive_contracts:
		rows = frappe.get_all(
			"Contract Utility Property Item",
			filters={"parent": ["in", inactive_contracts]},
			fields=["utility_property"],
			ignore_permissions=True,
		)
		inactive_props = {r.utility_property for r in rows if r.utility_property}

	data = {}
	for prop in properties:
		floor = prop.floor_level or unassigned
		if floor in skip:
			continue
		bucket = data.setdefault(floor, {"total": 0, "Available": 0, "Occupied": 0})
		bucket["total"] += 1

		status = prop.status
		if status == "Available" and prop.name in inactive_props:
			status = "Occupied"
		if status in ("Reserved", "Under Maintenance"):
			status = "Occupied"
		if status in bucket:
			bucket[status] += 1

	return data


@frappe.whitelist()
def rental_invoice_defaults():
	"""Client-specific values the Sales Invoice script needs. All configurable."""
	settings = get_settings()
	return {
		"item_code": settings.rent_item_code or "",
		"uom": settings.rent_uom or "",
		"income_account": settings.rent_income_account or "",
		"rent_field": settings.contract_rent_field or "",
	}


@frappe.whitelist()
def contract_rent_amount(contract):
	"""Read the configured rent field off a Contract, if one is configured."""
	field = get_settings().contract_rent_field
	if not field or not contract:
		return None
	if not frappe.get_meta("Contract").has_field(field):
		return None
	return frappe.db.get_value("Contract", contract, field)
