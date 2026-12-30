import frappe
from frappe.model.mapper import get_mapped_doc


@frappe.whitelist()
def make_estimation(source_name, target_doc=None):

    # Fetch source Opportunity
    opportunity = frappe.get_doc("Opportunity", source_name)

    opportunity.check_permission("read")

    # Prevent duplicate Estimation
    if opportunity.get("custom_estimation"):
        frappe.throw(
            "An Estimation has already been created: "
            + opportunity.custom_estimation
        )

    if not frappe.has_permission("Estimation", "create"):
        frappe.throw("Not permitted to create Estimation")

    # Map Opportunity to Estimation
    def postprocess(source, target):

        # Link Estimation back to Opportunity
        target.opportunity = source.name

        # Add additional post-processing here if required

    doc = get_mapped_doc(
        "Opportunity",
        source_name,
        {
            "Opportunity": {
                "doctype": "Estimation",

                "field_map": {
                    "name": "opportunity",
                    "custom_division": "custom_division",
                    "currency": "currency",
                    "opportunity_amount": "opportunity_amount",
                    "expected_closing": "expected_closing",
                    "sales_stage": "sales_stage",
                    "opportunity_type": "opportunity_type",
                    "website": "website",
                    "city": "city",
                    "state": "state",
                    "country": "country",
                    "territory": "territory",
                    "industry": "industry",
                    "market_segment": "market_segment",
                    "no_of_employees": "no_of_employees",
                    "annual_revenue": "annual_revenue"
                },

                "field_no_map": [
                    "name",
                    "naming_series"
                ]
            }
        },
        target_doc,
        postprocess
    )

    return doc


def link_estimation_to_opportunity(doc, method=None):

    opportunity_name = doc.get("opportunity")

    if not opportunity_name:
        return

    if not frappe.db.exists("Opportunity", opportunity_name):
        return

    frappe.db.set_value(
        "Opportunity",
        opportunity_name,
        "custom_estimation",
        doc.name,
        update_modified=True
    )