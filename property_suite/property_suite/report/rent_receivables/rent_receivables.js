// Copyright (c) 2026, Property Suite and contributors
// For license information, please see license.txt

frappe.query_reports["Rent Receivables"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
		},
	],
};
