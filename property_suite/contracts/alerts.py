# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Shared logic for rental (Contract) and Maintenance Contract expiry alerts."""

import frappe
from frappe.utils import add_days, date_diff, getdate, nowdate

from property_suite.config.settings import get_settings

RENTAL = "Contract"
MAINTENANCE = "Maintenance Contract"

DISMISSAL = "Contract Alert Dismissal"


def _window():
	today = nowdate()
	return today, add_days(today, get_settings().alert_window_days)


def get_expiring_rentals():
	today, last_day = _window()
	rows = frappe.get_all(
		RENTAL,
		filters={"docstatus": 1, "status": "Active", "end_date": ["between", [today, last_day]]},
		fields=["name", "party_name", "end_date"],
		order_by="end_date asc",
		ignore_permissions=True,
	)
	return [
		{
			"dt": RENTAL,
			"kind": "rental",
			"name": r.name,
			"party": r.party_name or "",
			"end_date": str(r.end_date),
			"days_left": date_diff(r.end_date, today),
		}
		for r in rows
	]


def get_expiring_maintenance():
	today, last_day = _window()
	rows = frappe.get_all(
		MAINTENANCE,
		filters={"status": ["!=", "Expired"], "end_date": ["between", [today, last_day]]},
		fields=["name", "company_name", "end_date"],
		order_by="end_date asc",
		ignore_permissions=True,
	)
	return [
		{
			"dt": MAINTENANCE,
			"kind": "maintenance",
			"name": r.name,
			"party": r.company_name or "",
			"end_date": str(r.end_date),
			"days_left": date_diff(r.end_date, today),
		}
		for r in rows
	]


def dismissal_key(doctype, name, end_date):
	return "{0}::{1}::{2}".format(doctype, name, end_date)


def suppressed_keys(user):
	"""Keys this user has dismissed permanently, or snoozed without the snooze lapsing."""
	today = getdate(nowdate())
	keys = set()
	for row in frappe.get_all(
		DISMISSAL,
		filters={"user": user},
		fields=["ref_doctype", "ref_name", "ref_end_date", "snooze_until"],
		ignore_permissions=True,
	):
		if row.snooze_until and getdate(row.snooze_until) < today:
			continue
		keys.add(dismissal_key(row.ref_doctype, row.ref_name, row.ref_end_date))
	return keys


def get_expiring_contracts(user=None):
	"""Every expiring contract of both kinds, annotated with this user's dismissals."""
	rows = get_expiring_maintenance() + get_expiring_rentals()
	hidden = suppressed_keys(user or frappe.session.user)
	for row in rows:
		row["suppressed"] = 1 if dismissal_key(row["dt"], row["name"], row["end_date"]) in hidden else 0
	rows.sort(key=lambda r: r["days_left"])
	return rows


def alert_recipients():
	"""Every enabled desk user - new users are covered with no role bookkeeping."""
	return frappe.get_all(
		"User",
		filters={"enabled": 1, "user_type": "System User"},
		pluck="name",
		ignore_permissions=True,
	)
