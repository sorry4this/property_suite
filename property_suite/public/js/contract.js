// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt

frappe.ui.form.on("Contract", {
	refresh(frm) {
		// only offer properties that are free
		frm.set_query("utility_property", "properties", function () {
			return { filters: { status: "Available" } };
		});
		show_expiry_banner(frm);
	},

	start_date(frm) {
		sync_property_dates(frm);
	},

	end_date(frm) {
		sync_property_dates(frm);
	},
});

frappe.ui.form.on("Contract Utility Property Item", {
	start_date(frm, cdt, cdn) {
		calculate_months(cdt, cdn);
	},

	end_date(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (frm.doc.end_date && row.end_date > frm.doc.end_date) {
			frappe.model.set_value(cdt, cdn, "end_date", frm.doc.end_date);
			frappe.msgprint(
				__("End date cannot exceed the contract end date: {0}", [
					frappe.datetime.str_to_user(frm.doc.end_date),
				])
			);
			return;
		}
		calculate_months(cdt, cdn);
	},

	properties_add(frm, cdt, cdn) {
		if (frm.doc.start_date) {
			frappe.model.set_value(cdt, cdn, "start_date", frm.doc.start_date);
		}
		if (frm.doc.end_date) {
			frappe.model.set_value(cdt, cdn, "end_date", frm.doc.end_date);
			calculate_months(cdt, cdn);
		}
	},
});

function show_expiry_banner(frm) {
	if (frm.doc.docstatus !== 1 || frm.doc.status !== "Active" || !frm.doc.end_date) {
		return;
	}
	const days = frappe.datetime.get_diff(frm.doc.end_date, frappe.datetime.now_date());
	if (days <= 0 || days > 120) {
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
}

function sync_property_dates(frm) {
	if (!frm.doc.start_date || !frm.doc.end_date) {
		return;
	}
	(frm.doc.properties || []).forEach(function (row) {
		frappe.model.set_value(row.doctype, row.name, "start_date", frm.doc.start_date);
		frappe.model.set_value(row.doctype, row.name, "end_date", frm.doc.end_date);
		calculate_months(row.doctype, row.name);
	});
}

function calculate_months(cdt, cdn) {
	const row = locals[cdt][cdn];
	if (!row.start_date || !row.end_date) {
		return;
	}
	const start = frappe.datetime.str_to_obj(row.start_date);
	const end = frappe.datetime.str_to_obj(row.end_date);
	let months = (end.getFullYear() - start.getFullYear()) * 12 + (end.getMonth() - start.getMonth());
	if (months < 0) {
		months = 0;
	}
	frappe.model.set_value(cdt, cdn, "contract_length_months", months);
}
