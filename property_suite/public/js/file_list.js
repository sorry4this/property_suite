// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt
//
// Default new uploads in the File manager to public.
//
// NOTE: prefer `make_attachments_public: 1` on the DocType itself. Forcing
// is_private = 0 server-side after the controller has already written to
// /private/files/ produces "The File URL you've entered is incorrect".

frappe.provide("property_suite");

(function () {
	if (!frappe.ui || !frappe.ui.FileUploader || frappe.ui.FileUploader.__ps_public_default) {
		return;
	}
	const Original = frappe.ui.FileUploader;
	const Patched = function (opts) {
		opts = opts || {};
		if (opts.make_attachments_public === undefined) {
			opts.make_attachments_public = true;
		}
		return new Original(opts);
	};
	Patched.prototype = Original.prototype;
	Patched.__ps_public_default = true;
	frappe.ui.FileUploader = Patched;
})();
