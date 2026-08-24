# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Post-install setup.

Deliberately creates structure only - no contracts, properties, companies or
any other client data. Everything client-specific is left blank in
`Property Suite Settings` for the deployer to fill in.
"""

import frappe

DEFAULT_FOLDERS = []


def after_install():
	create_settings()
	frappe.db.commit()
	print("\nProperty Suite installed.")
	print("Next: open 'Property Suite Settings' and fill in the client-specific values")
	print("(rent item, income account, attachment folder, quick-access folders).\n")


def create_settings():
	"""Materialise the Single doctype so it is editable straight after install."""
	if not frappe.db.exists("DocType", "Property Suite Settings"):
		return
	doc = frappe.get_single("Property Suite Settings")
	doc.flags.ignore_permissions = True
	doc.save()


def ensure_folder(folder_name, parent="Home"):
	"""Create a File folder if it does not already exist. Returns its name.

	Not called during install - deployments differ - but available to setup
	scripts and to `bench execute`.
	"""
	existing = frappe.db.exists("File", {"is_folder": 1, "file_name": folder_name, "folder": parent})
	if existing:
		return existing
	doc = frappe.get_doc(
		{"doctype": "File", "file_name": folder_name, "is_folder": 1, "folder": parent}
	)
	doc.insert(ignore_permissions=True)
	return doc.name
