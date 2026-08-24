// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt
//
// Login popup for contracts nearing expiry.
//
// Data comes from a whitelisted endpoint rather than a direct client query, so
// users without read access on Contract / Maintenance Contract still get
// warned. Dismissals are stored server-side and therefore follow the user
// across browsers and devices.
frappe.provide("property_suite.expiry_popup");

property_suite.expiry_popup.payload = function (rows) {
	return JSON.stringify(
		rows.map(function (c) {
			return { dt: c.dt, name: c.name, end_date: c.end_date };
		})
	);
};

// mode: "permanent" (never again for this end date), "month" (snooze),
// "later" (records nothing - reappears next login)
property_suite.expiry_popup.dismiss = function (rows, mode, done) {
	if (mode === "later") {
		done && done();
		return;
	}
	frappe.call({
		method: "property_suite.api.dismiss_contract_alerts",
		args: { mode: mode, items: property_suite.expiry_popup.payload(rows) },
		callback: function () {
			done && done();
		},
	});
};

property_suite.expiry_popup.inject_css = function () {
	if (document.getElementById("ps-expiry-css")) {
		return;
	}
	var css =
		".ps-expiry{font-size:13px}" +
		".ps-expiry-lead{font-weight:600;margin-bottom:12px;color:var(--text-color)}" +
		".ps-expiry-table{width:100%;border-collapse:collapse}" +
		".ps-expiry-table th,.ps-expiry-table td{padding:7px 10px;border-bottom:1px solid var(--border-color)}" +
		".ps-expiry-table th{background:var(--subtle-fg);font-weight:700}" +
		".ps-link{cursor:pointer;text-decoration:underline}" +
		".ps-days{display:inline-block;padding:2px 10px;border-radius:12px;font-weight:700;color:#fff;background:#e67e22}" +
		".ps-days-urgent{background:#c0392b}";
	var el = document.createElement("style");
	el.id = "ps-expiry-css";
	el.appendChild(document.createTextNode(css));
	document.head.appendChild(el);
};

property_suite.expiry_popup.show = function (rows) {
	property_suite.expiry_popup.inject_css();
	var can_read = {};

	var html =
		'<div class="ps-expiry">' +
		'<div class="ps-expiry-lead">' +
		__("You have {0} contract(s) approaching expiry:", [rows.length]) +
		"</div>" +
		'<table class="ps-expiry-table"><thead><tr>' +
		"<th>" + __("Type") + "</th><th>" + __("Contract") + "</th><th>" + __("Party") +
		"</th><th>" + __("End Date") + "</th><th>" + __("Remaining") + "</th>" +
		"</tr></thead><tbody>";

	rows.forEach(function (c) {
		if (can_read[c.dt] === undefined) {
			can_read[c.dt] = frappe.model.can_read(c.dt);
		}
		var type_label = c.kind === "maintenance" ? __("Maintenance") : __("Rental");
		var name_cell = can_read[c.dt]
			? '<a class="ps-link" data-dt="' + encodeURIComponent(c.dt) +
			  '" data-dn="' + encodeURIComponent(c.name) + '">' +
			  frappe.utils.escape_html(c.name) + "</a>"
			: frappe.utils.escape_html(c.name);

		html +=
			"<tr><td>" + type_label + "</td><td>" + name_cell + "</td><td>" +
			frappe.utils.escape_html(c.party || "") + "</td><td>" +
			frappe.datetime.str_to_user(c.end_date) + '</td><td><span class="' +
			(c.days_left <= 30 ? "ps-days ps-days-urgent" : "ps-days") + '">' +
			__("{0} day(s)", [c.days_left]) + "</span></td></tr>";
	});

	html += "</tbody></table></div>";

	var d = new frappe.ui.Dialog({
		title: __("Contracts approaching expiry"),
		size: "large",
	});
	d.$body.html(html);

	d.$body.find(".ps-link").on("click", function () {
		var dt = decodeURIComponent($(this).attr("data-dt"));
		var dn = decodeURIComponent($(this).attr("data-dn"));
		property_suite.expiry_popup.dismiss(rows, "later", null);
		d.hide();
		frappe.set_route("Form", dt, dn);
	});

	var choose = function (mode) {
		d.disable_primary_action();
		property_suite.expiry_popup.dismiss(rows, mode, function () {
			d.hide();
		});
	};

	d.set_primary_action(__("Noted, don't show again"), function () {
		choose("permanent");
	});
	d.add_custom_action(__("Remind me in a month"), function () {
		choose("month");
	});
	// Closing the dialog any other way means the same as this.
	d.add_custom_action(__("Remind me later"), function () {
		choose("later");
	});

	d.show();
};

property_suite.expiry_popup.check = function () {
	if (!frappe.session || frappe.session.user === "Guest") {
		return;
	}
	frappe.call({
		method: "property_suite.api.expiring_contracts",
		callback: function (r) {
			var rows = (r && r.message && r.message.contracts) || [];
			var due = rows.filter(function (c) {
				return !c.suppressed;
			});
			if (due.length) {
				property_suite.expiry_popup.show(due);
			}
		},
	});
};

$(document).on("toolbar_setup", function () {
	if (property_suite.expiry_popup._ran) {
		return;
	}
	property_suite.expiry_popup._ran = true;
	// let the desk finish painting before interrupting the user
	setTimeout(property_suite.expiry_popup.check, 2500);
});
