# Copyright (c) 2026, Property Suite and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class ContractAlertDismissal(Document):
	"""One row per (user, contract, end date) that a user has dismissed or snoozed.

	The end date is part of the identity on purpose: if a contract is renewed the
	stored row no longer matches and the alert deliberately comes back.
	"""

	pass
