app_name = "property_suite"
app_title = "Property Suite"
app_publisher = "Property Suite"
app_description = "Property, rental and maintenance-contract extensions for ERPNext"
app_email = "you@example.com"
app_license = "mit"

# Utility Property and the rental doctypes come from utility_billing. Without it
# Frappe silently skips entire fixture files, so the dependency is declared.
required_apps = ["erpnext", "utility_billing"]

# ---------------------------------------------------------------------------
# Desk assets
# ---------------------------------------------------------------------------

app_include_js = ["/assets/property_suite/js/expiry_popup.js"]

doctype_js = {
	"Contract": "public/js/contract.js",
	"Sales Invoice": "public/js/sales_invoice.js",
	"Payment Entry": "public/js/payment_entry.js",
	"Utility Property": "public/js/utility_property.js",
	"File": "public/js/file.js",
}

doctype_list_js = {"File": "public/js/file_list.js"}

# ---------------------------------------------------------------------------
# Fixtures - GUI-built records that ship with the app
# ---------------------------------------------------------------------------

fixtures = [
	{"dt": "Custom HTML Block", "filters": [["name", "in", [
		"Contract Expiry Alerts",
		"Maintenance Expiry Alerts",
		"Folder Quick Access",
		"Floor Availability Card",
		"Floor Availability Employee",
	]]]},
	{"dt": "Custom Field", "filters": [["dt", "in", [
		"Contract", "Utility Property", "Utility Service Request",
		"Sales Invoice", "Sales Invoice Item", "Sales Order", "Sales Order Item",
		"Item Price", "Item", "Item Group", "File", "Auto Repeat",
		"Customer", "Contact", "Issue", "Warranty Claim", "BOM",
	]]]},
	{"dt": "Property Setter", "filters": [["doc_type", "in", [
		"Utility Property", "Contract", "Utility Service Request", "File",
		"Auto Repeat", "Sales Invoice",
	]]]},
	{"dt": "Notification", "filters": [["name", "in", ["Tenancy Ending"]]]},
	{"dt": "Role", "filters": [["name", "in", [
		"Property Manager",
		"Property User",
		"Property Viewer",
		"Dashboard Viewer",
		"Dashboard Block Viewer",
		"Employee - Limited",
	]]]},
]

# ---------------------------------------------------------------------------
# Document events
# ---------------------------------------------------------------------------

doc_events = {
	"File": {
		"before_insert": "property_suite.contracts.events.route_maintenance_contract_file",
	},
	"Contract": {
		"on_update": "property_suite.contracts.events.push_party_name_to_properties",
		"on_cancel": "property_suite.contracts.events.clear_party_name_on_properties",
	},
	"Sales Invoice": {
		"validate": "property_suite.contracts.events.set_contract_invoice_due_date",
	},
	"Payment Entry": {
		"before_insert": "property_suite.contracts.events.relax_payment_reference_mandatory",
		"before_submit": "property_suite.contracts.events.relax_payment_reference_mandatory",
	},
}

# ---------------------------------------------------------------------------
# Scheduled jobs
# ---------------------------------------------------------------------------

scheduler_events = {
	"daily": [
		"property_suite.tasks.refresh_maintenance_contract_status",
		"property_suite.tasks.send_expiry_notifications",
		"property_suite.tasks.sync_property_status_from_contracts",
	],
}

# ---------------------------------------------------------------------------
# Install
# ---------------------------------------------------------------------------

after_install = "property_suite.install.after_install"
