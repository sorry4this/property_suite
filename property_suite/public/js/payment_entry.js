// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt
//
// Cheque number / date are not mandatory in this deployment.

frappe.ui.form.on("Payment Entry", {
	refresh: clear_reference_mandatory,
	paid_to: clear_reference_mandatory,
	paid_from: clear_reference_mandatory,
	mode_of_payment: clear_reference_mandatory,
	payment_type: clear_reference_mandatory,
});

function clear_reference_mandatory(frm) {
	frm.set_df_property("reference_no", "reqd", 0);
	frm.set_df_property("reference_date", "reqd", 0);
}
