import frappe
from frappe.model.mapper import get_mapped_doc


@frappe.whitelist()
def make_quotation(source_name, target_doc=None):

    # Fetch the source Estimation
    estimation = frappe.get_doc("Estimation", source_name)
    estimation.check_permission("read")

    # Check Quotation creation permission
    if not frappe.has_permission("Quotation", "create"):
        frappe.throw("Not permitted to create Quotation")

    # Set values after mapping
    def set_missing_values(source, target):

        # Carry Opportunity reference
        target.opportunity = source.opportunity

        # Run Quotation's standard methods
        target.run_method("set_missing_values")
        target.run_method("calculate_taxes_and_totals")

    # Map Estimation into Quotation
    doc = get_mapped_doc(
        "Estimation",
        source_name,
        {
            "Estimation": {
                "doctype": "Quotation",
                "field_no_map": [
                    "name",
                    "naming_series"
                ],
            },

            "Estimate Costing Item": {
                "doctype": "Quotation Item",
                "field_map": {
                    "set_name": "item_code",
                    "list_price": "rate",
                },
            },

            "Estimate Sales Taxes and Charges": {
                "doctype": "Sales Taxes and Charges",
            },

            "Estimate Payment Schedule": {
                "doctype": "Payment Schedule",
            },
        },
        target_doc,
        set_missing_values,
    )

    return doc