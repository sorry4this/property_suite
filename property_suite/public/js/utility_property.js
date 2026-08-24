// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt
//
// Limited employees may browse the property list but not open a record.

frappe.ui.form.on("Utility Property", {
	onload(frm) {
		const staff_roles = ["System Manager", "Property Manager", "Property User", "Property Viewer"];
		const is_staff = staff_roles.some(function (role) {
			return frappe.user.has_role(role);
		});
		if (frappe.user.has_role("Employee - Limited") && !is_staff) {
			frappe.set_route("List", "Utility Property");
		}
	},
});
