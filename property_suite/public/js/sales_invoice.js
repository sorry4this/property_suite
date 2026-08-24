// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt
//
// Pulls the rent line off the linked Contract. Item code, UOM, income account
// and the contract's rent fieldname all come from Property Suite Settings -
// nothing here is specific to any one client.

frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
		set_contract_query(frm);
	},

	customer(frm) {
		frm.set_value("custom_contract", "");
		set_contract_query(frm);
	},

	custom_contract(frm) {
		if (!frm.doc.custom_contract) {
			frm.clear_table("items");
			frm.refresh_field("items");
			return;
		}

		const contract = frm.doc.custom_contract;

		frappe.call({
			method: "property_suite.api.rental_invoice_defaults",
			callback: function (res) {
				const defaults = (res && res.message) || {};
				if (!defaults.item_code) {
					// not configured for this deployment - leave the invoice alone
					return;
				}
				frappe.call({
					method: "property_suite.api.contract_rent_amount",
					args: { contract: contract },
					callback: function (r2) {
						// the user may have changed contract while we were waiting
						if (frm.doc.custom_contract !== contract) {
							return;
						}
						const rent = r2 && r2.message;
						if (!rent || rent <= 0) {
							frappe.msgprint(__("No rent value is set on this contract."));
							return;
						}
						apply_rent_row(frm, defaults, rent);
					},
				});
			},
		});
	},
});

function set_contract_query(frm) {
	frm.set_query("custom_contract", function () {
		return { filters: { party_name: frm.doc.customer, docstatus: 1 } };
	});
}

function apply_rent_row(frm, defaults, rent) {
	frm.clear_table("items");
	const row = frm.add_child("items");
	frm.refresh_field("items");

	frappe.model.set_value(row.doctype, row.name, "item_code", defaults.item_code).then(function () {
		const values = { qty: 1, rate: rent };
		if (defaults.uom) {
			values.uom = defaults.uom;
		}
		if (defaults.income_account) {
			values.income_account = defaults.income_account;
		}
		// set_value returns a promise per field; chain rather than guessing a timeout
		Object.keys(values).reduce(function (chain, field) {
			return chain.then(function () {
				return frappe.model.set_value(row.doctype, row.name, field, values[field]);
			});
		}, Promise.resolve()).then(function () {
			frm.refresh_field("items");
		});
	});
}
