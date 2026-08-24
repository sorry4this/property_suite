# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Document event handlers. Wired up in hooks.py -> doc_events."""

import frappe
from frappe.utils import add_days

from property_suite.config.settings import get_settings

# --------------------------------------------------------------------------
# File
# --------------------------------------------------------------------------


def route_maintenance_contract_file(doc, method=None):
	"""File attachments on a Maintenance Contract into the configured folder."""
	if doc.attached_to_doctype != "Maintenance Contract":
		return
	folder_name = get_settings().maintenance_folder_name
	if not folder_name:
		return
	folder = frappe.db.exists("File", {"is_folder": 1, "file_name": folder_name})
	if folder:
		doc.folder = folder


# --------------------------------------------------------------------------
# Contract  <->  Utility Property
# --------------------------------------------------------------------------


def _linked_properties(contract_name):
	if not frappe.db.table_exists("Contract Utility Property Item"):
		return []
	rows = frappe.get_all(
		"Contract Utility Property Item",
		filters={"parent": contract_name},
		fields=["utility_property"],
		ignore_permissions=True,
	)
	return [r.utility_property for r in rows if r.utility_property]


def push_party_name_to_properties(doc, method=None):
	"""Mirror the tenant name onto each linked property for list-view convenience."""
	for prop in _linked_properties(doc.name):
		frappe.db.set_value("Utility Property", prop, "party_name", doc.party_name, update_modified=False)


def clear_party_name_on_properties(doc, method=None):
	for prop in _linked_properties(doc.name):
		frappe.db.set_value("Utility Property", prop, "party_name", "", update_modified=False)


# --------------------------------------------------------------------------
# Sales Invoice
# --------------------------------------------------------------------------


def set_contract_invoice_due_date(doc, method=None):
	"""Give contract-linked invoices a fixed payment window."""
	if not doc.get("custom_contract") or not doc.posting_date:
		return
	if not doc.is_new():
		return
	due_days = get_settings().invoice_due_days
	if not due_days:
		return
	doc.due_date = add_days(doc.posting_date, due_days)


# --------------------------------------------------------------------------
# Payment Entry
# --------------------------------------------------------------------------


def relax_payment_reference_mandatory(doc, method=None):
	"""Cheque number / date are not mandatory in this deployment."""
	doc.flags.ignore_mandatory = True
