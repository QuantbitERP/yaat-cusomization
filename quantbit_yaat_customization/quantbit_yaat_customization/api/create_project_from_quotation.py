
import frappe
from frappe.model.mapper import get_mapped_doc


@frappe.whitelist()
def make_project(source_name, target_doc=None):

    # Fetch source Quotation
    quotation = frappe.get_doc("Quotation", source_name)
    quotation.check_permission("read")

    # Check Project creation permission
    if not frappe.has_permission("Project", "create"):
        frappe.throw("Not permitted to create Project")

    def set_missing_values(source, target):

        # Link Project to its source Quotation
        target.custom_quotation = source.name

        # Carry forward Division
        target.custom_division = source.custom_division

        # Carry forward customer and company
        target.customer = source.party_name
        target.company = source.company

    # Map Quotation into Project
    doc = get_mapped_doc(
        "Quotation",
        source_name,
        {
            "Quotation": {
                "doctype": "Project",
                "field_map": {
                    "custom_project": "project_name",
                    "company": "company",
                    "custom_division": "custom_division",
                },
                "field_no_map": [
                    "name",
                    "naming_series"
                ],
            },
        },
        target_doc,
        set_missing_values,
    )

    return doc
