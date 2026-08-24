# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days, getdate, nowdate

from property_suite.config.settings import get_settings

ACTIVE = "Active"
EXPIRING_SOON = "Expiring Soon"
EXPIRED = "Expired"


def evaluate_status(end_date, threshold_days=None):
	"""Return the status a contract with this end date should have."""
	if not end_date:
		return None
	if threshold_days is None:
		threshold_days = get_settings().expiring_soon_days
	today = getdate(nowdate())
	end = getdate(end_date)
	if end < today:
		return EXPIRED
	if end <= getdate(add_days(today, threshold_days)):
		return EXPIRING_SOON
	return ACTIVE


class MaintenanceContract(Document):
	def validate(self):
		if self.start_date and self.end_date and getdate(self.end_date) < getdate(self.start_date):
			frappe.throw(frappe._("End Date cannot be before Start Date"))
		status = evaluate_status(self.end_date)
		if status:
			self.status = status
