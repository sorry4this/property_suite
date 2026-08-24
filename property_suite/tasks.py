# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Scheduled jobs. Wired up in hooks.py -> scheduler_events."""

import frappe
from frappe.utils import getdate, nowdate

from property_suite.config.settings import get_settings
from property_suite.contracts import alerts
from property_suite.property_suite.doctype.maintenance_contract.maintenance_contract import (
	evaluate_status,
)

# Subjects are translatable so a new deployment can ship its own language.
RENTAL_SUBJECT = "Contract expiring: {name} - {party} in {days} day(s)"
MAINTENANCE_SUBJECT = "Maintenance contract expiring: {name} - {party} in {days} day(s)"


def refresh_maintenance_contract_status():
	"""Keep Maintenance Contract.status in step with the calendar."""
	threshold = get_settings().expiring_soon_days
	for row in frappe.get_all(
		"Maintenance Contract", fields=["name", "end_date", "status"], ignore_permissions=True
	):
		if not row.end_date:
			continue
		new_status = evaluate_status(row.end_date, threshold)
		if new_status and new_status != row.status:
			frappe.db.set_value("Maintenance Contract", row.name, "status", new_status)


def _notify(rows, subject_template, doctype):
	users = alerts.alert_recipients()
	for contract in rows:
		subject = frappe._(subject_template).format(
			name=contract["name"], party=contract["party"], days=contract["days_left"]
		)
		for user in users:
			exists = frappe.db.exists(
				"Notification Log",
				{
					"for_user": user,
					"document_type": doctype,
					"document_name": contract["name"],
					"subject": subject,
				},
			)
			if exists:
				continue
			frappe.get_doc(
				{
					"doctype": "Notification Log",
					"for_user": user,
					"type": "Alert",
					"document_type": doctype,
					"document_name": contract["name"],
					"subject": subject,
					"email_content": frappe._("{0} ({1}) expires on {2}.").format(
						contract["name"], contract["party"], contract["end_date"]
					),
				}
			).insert(ignore_permissions=True)


def send_expiry_notifications():
	"""Daily bell notification for both contract kinds, for every desk user."""
	if not get_settings().enable_bell_alerts:
		return
	_notify(alerts.get_expiring_maintenance(), MAINTENANCE_SUBJECT, alerts.MAINTENANCE)
	_notify(alerts.get_expiring_rentals(), RENTAL_SUBJECT, alerts.RENTAL)


def sync_property_status_from_contracts():
	"""Derive Utility Property.status from the contracts that reference it.

	Skipped entirely when utility_billing is not installed.
	"""
	if not frappe.db.table_exists("Utility Property"):
		return

	today = getdate(nowdate())
	flags = {}
	contracts = frappe.get_all(
		"Contract",
		filters={"docstatus": 1},
		fields=["name", "is_signed", "start_date", "end_date"],
		ignore_permissions=True,
	)
	for contract in contracts:
		start = getdate(contract.start_date) if contract.start_date else None
		end = getdate(contract.end_date) if contract.end_date else None
		is_future = start is not None and start > today
		is_current = bool(
			contract.is_signed and start is not None and start <= today and (end is None or end >= today)
		)
		rows = frappe.get_all(
			"Contract Utility Property Item",
			filters={"parent": contract.name, "is_active": 1},
			fields=["utility_property"],
			ignore_permissions=True,
		)
		for row in rows:
			if not row.utility_property:
				continue
			flag = flags.setdefault(row.utility_property, {"occupied": False, "reserved": False})
			if is_current:
				flag["occupied"] = True
			elif is_future:
				flag["reserved"] = True

	for prop, flag in flags.items():
		current = frappe.db.get_value("Utility Property", prop, "status")
		if current == "Under Maintenance":
			continue
		if flag["occupied"]:
			target = "Occupied"
		elif flag["reserved"]:
			target = "Reserved"
		else:
			target = "Available"
		if current != target:
			frappe.db.set_value("Utility Property", prop, "status", target)
