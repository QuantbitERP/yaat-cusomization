app_name = "quantbit_yaat_customization"
app_title = "Quantbit Yaat Customization"
app_publisher = "Quantbit Technologies PVT Ltd"
app_description = "Quantbit Yaat Customization"
app_email = "support@quantbit.io"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "quantbit_yaat_customization",
# 		"logo": "/assets/quantbit_yaat_customization/logo.png",
# 		"title": "Quantbit Yaat Customization",
# 		"route": "/quantbit_yaat_customization",
# 		"has_permission": "quantbit_yaat_customization.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `quantbit_yaat_customization/dock/quantbit_yaat_customization/quantbit_yaat_customization.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/quantbit_yaat_customization/css/quantbit_yaat_customization.css"
# app_include_js = "/assets/quantbit_yaat_customization/js/quantbit_yaat_customization.js"

# include js, css files in header of web template
# web_include_css = "/assets/quantbit_yaat_customization/css/quantbit_yaat_customization.css"
# web_include_js = "/assets/quantbit_yaat_customization/js/quantbit_yaat_customization.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "quantbit_yaat_customization/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "quantbit_yaat_customization/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "quantbit_yaat_customization.utils.jinja_methods",
# 	"filters": "quantbit_yaat_customization.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "quantbit_yaat_customization.install.before_install"
# after_install = "quantbit_yaat_customization.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "quantbit_yaat_customization.uninstall.before_uninstall"
# after_uninstall = "quantbit_yaat_customization.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "quantbit_yaat_customization.utils.before_app_install"
# after_app_install = "quantbit_yaat_customization.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "quantbit_yaat_customization.utils.before_app_uninstall"
# after_app_uninstall = "quantbit_yaat_customization.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "quantbit_yaat_customization.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "quantbit_yaat_customization.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "quantbit_yaat_customization.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["quantbit_yaat_customization.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"quantbit_yaat_customization.tasks.all"
# 	],
# 	"daily": [
# 		"quantbit_yaat_customization.tasks.daily"
# 	],
# 	"hourly": [
# 		"quantbit_yaat_customization.tasks.hourly"
# 	],
# 	"weekly": [
# 		"quantbit_yaat_customization.tasks.weekly"
# 	],
# 	"monthly": [
# 		"quantbit_yaat_customization.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "quantbit_yaat_customization.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "quantbit_yaat_customization.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "quantbit_yaat_customization.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "quantbit_yaat_customization.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["quantbit_yaat_customization.utils.before_request"]
# after_request = ["quantbit_yaat_customization.utils.after_request"]

# Job Events
# ----------
# before_job = ["quantbit_yaat_customization.utils.before_job"]
# after_job = ["quantbit_yaat_customization.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"quantbit_yaat_customization.auth.validate"
# ]

# on_social_login = "quantbit_yaat_customization.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


doctype_js = {
    "Opportunity": "public/js/opportunity.js",
    "Quotation": "public/js/quotation.js",
    "Sales Order": "public/js/sales_order.js",
    "Delivery Note": "public/js/delivery_note.js",
    "Sales Invoice": "public/js/sales_invoice.js",
    "Purchase Receipt": "public/js/purchase_receipt.js",
    "Purchase Invoice": "public/js/purchase_invoice.js",
    "Project": "public/js/project.js",
    "Material Request": "public/js/material_request.js",
    "Supplier Quotation": "public/js/supplier_quotation.js",
    "Purchase Order": "public/js/purchase_order.js",
    "Payment Entry": "public/js/payment_entry.js",
}
doc_events = {
    "Estimation": {
        "after_insert": "quantbit_yaat_customization.quantbit_yaat_customization.api.create_estimation_from_quotation.link_estimation_to_opportunity"
    },
    "Delivery Note": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
    "Sales Invoice": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
    "Supplier Quotation": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
    "Purchase Order": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
    "Purchase Receipt": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
    "Purchase Invoice": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
    "Payment Entry": {"validate": "quantbit_yaat_customization.quantbit_yaat_customization.api.dimension_validation.validate_dimensions"},
}

override_whitelisted_methods = {
    "frappe.desk.query_report.get_script": "quantbit_yaat_customization.quantbit_yaat_customization.api.supplier_quotation_comparison.get_script"
}

fixtures = [
    {
        "dt": "Custom Field",
        "filters": [
            ["fieldname", "in", ["custom_division", "custom_project", "custom_quotation"]],
            [
                "dt",
                "in",
                [
                    "Lead",
                    "Opportunity",
                    "Estimation",
                    "Quotation",
                    "Project",
                    "Sales Order",
                    "Delivery Note",
                    "Sales Invoice",
                    "Material Request",
                    "Material Request Item",
                    "Supplier Quotation",
                    "Purchase Order",
                    "Purchase Receipt",
                    "Purchase Invoice",
                    "Stock Entry",
                    "Payment Entry",
                ],
            ],
        ],
    },
    {
        "dt": "Property Setter",
        "filters": [
            [
                "doc_type",
                "in",
                [
                    "Sales Order",
                    "Delivery Note",
                    "Sales Invoice",
                    "Purchase Order",
                    "Purchase Receipt",
                    "Purchase Invoice",
                    "Supplier Quotation",
                    "Material Request Item",
                    "Stock Entry",
                    "Payment Entry",
                ],
            ],
            ["field_name", "in", ["project", "accounting_dimensions_section"]],
            ["property", "in", ["reqd", "collapsible"]],
        ],
    },
]
