# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Units per floor, split by availability.

Replaces a query report that hardcoded one building's Arabic floor names in its
ORDER BY. Floor ordering is derived from any digits in the label, and the floors
to leave out come from Property Suite Settings rather than the SQL.
"""

import frappe
from frappe import _

from property_suite.config.settings import excluded_floors, get_settings


def execute(filters=None):
	return get_columns(), get_data()


def get_columns():
	return [
		{"label": _("Floor"), "fieldname": "floor", "fieldtype": "Data", "width": 180},
		{"label": _("Total Units"), "fieldname": "total", "fieldtype": "Int", "width": 120},
		{"label": _("Available"), "fieldname": "available", "fieldtype": "Int", "width": 110},
		{"label": _("Occupied"), "fieldname": "occupied", "fieldtype": "Int", "width": 110},
	]


def floor_sort_key(label):
	"""Order by the first number in the label; unnumbered floors sort last."""
	digits = "".join(c for c in label if c.isdigit())
	return (0, int(digits), label) if digits else (1, 0, label)


def get_data():
	settings = get_settings()
	skip = set(excluded_floors())
	unassigned = settings.unassigned_floor_label or _("Unassigned")

	buckets = {}
	for prop in frappe.get_all(
		"Utility Property", filters={"is_group": 0}, fields=["floor_level", "status"]
	):
		floor = prop.floor_level or unassigned
		if floor in skip:
			continue
		row = buckets.setdefault(floor, {"floor": floor, "total": 0, "available": 0, "occupied": 0})
		row["total"] += 1
		if prop.status == "Available":
			row["available"] += 1
		else:
			row["occupied"] += 1

	return sorted(buckets.values(), key=lambda r: floor_sort_key(r["floor"]))
