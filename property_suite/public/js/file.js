// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt

frappe.ui.form.on("File", {
	onload(frm) {
		// honour ?folder=... so uploads land where the user came from
		if (!frm.is_new()) {
			return;
		}
		const folder = new URLSearchParams(window.location.search).get("folder");
		if (folder) {
			frm.set_value("folder", decodeURIComponent(folder));
		}
	},
});
