# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt
"""Outstanding rent per customer, split into prior months and the current month.

Only invoices linked to a Contract are counted, so utility and one-off invoices
do not distort the rent position.
"""

import frappe
from frappe import _


def execute(filters=None):
	return get_columns(), get_data(filters or {})


def get_columns():
	return [
		{"label": _("Customer"), "fieldname": "customer", "fieldtype": "Link",
		 "options": "Customer", "width": 240},
		{"label": _("Overdue (Previous Months)"), "fieldname": "previous",
		 "fieldtype": "Currency", "width": 190},
		{"label": _("Due This Month"), "fieldname": "current",
		 "fieldtype": "Currency", "width": 170},
		{"label": _("Paid"), "fieldname": "paid", "fieldtype": "Currency", "width": 150},
		{"label": _("Net Outstanding"), "fieldname": "outstanding",
		 "fieldtype": "Currency", "width": 170},
	]


def get_data(filters):
	conditions = ""
	values = {}
	if filters.get("company"):
		conditions += " and si.company = %(company)s"
		values["company"] = filters["company"]

	return frappe.db.sql(
		"""
		select
			si.customer as customer,
			round(sum(case when si.posting_date < date_sub(curdate(), interval dayofmonth(curdate()) - 1 day)
				then coalesce(si.outstanding_amount, 0) * coalesce(si.conversion_rate, 1)
				else 0 end), 2) as previous,
			round(sum(case when si.posting_date >= date_sub(curdate(), interval dayofmonth(curdate()) - 1 day)
				then coalesce(si.outstanding_amount, 0) * coalesce(si.conversion_rate, 1)
				else 0 end), 2) as current,
			round(sum(coalesce(si.base_grand_total, 0)
				- coalesce(si.outstanding_amount, 0) * coalesce(si.conversion_rate, 1)), 2) as paid,
			round(sum(coalesce(si.outstanding_amount, 0) * coalesce(si.conversion_rate, 1)), 2) as outstanding
		from `tabSales Invoice` si
		where si.docstatus = 1
			and si.custom_contract is not null
			and si.posting_date <= last_day(curdate())
			{conditions}
		group by si.customer
		order by outstanding desc
		""".format(conditions=conditions),
		values,
		as_dict=True,
	)
