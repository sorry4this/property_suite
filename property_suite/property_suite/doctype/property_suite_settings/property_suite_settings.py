# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class PropertySuiteSettings(Document):
	def validate(self):
		if self.alert_window_days is not None and self.alert_window_days < 0:
			frappe.throw(frappe._("Alert Window cannot be negative"))
		if self.expiring_soon_days is not None and self.expiring_soon_days < 0:
			frappe.throw(frappe._("Expiring Soon Threshold cannot be negative"))
		if self.snooze_days is not None and self.snooze_days < 1:
			frappe.throw(frappe._("Snooze Duration must be at least 1 day"))
