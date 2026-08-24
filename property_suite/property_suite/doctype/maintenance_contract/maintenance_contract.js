// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt

frappe.ui.form.on("Maintenance Contract", {
	refresh(frm) {
		if (frm.is_new() || !frm.doc.end_date || frm.doc.status === "Expired") {
			return;
		}
		const days = frappe.datetime.get_diff(frm.doc.end_date, frappe.datetime.now_date());
		if (days < 0) {
			return;
		}
		frm.dashboard.clear_headline();
		frm.dashboard.set_headline_alert(
			__("This contract expires in {0} day(s) - on {1}", [
				days,
				frappe.datetime.str_to_user(frm.doc.end_date),
			]),
			days <= 30 ? "red" : "orange"
		);
	},
});
