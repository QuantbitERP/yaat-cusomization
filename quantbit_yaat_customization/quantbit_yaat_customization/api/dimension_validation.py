import frappe

def _collect_sources(doc):
    sources = []
    if doc.doctype == "Delivery Note":
        sources = [("Sales Order", r.against_sales_order, "project", "custom_division")
                   for r in doc.items if r.against_sales_order]
    elif doc.doctype == "Sales Invoice":
        dns = [r.delivery_note for r in doc.items if r.delivery_note]
        if dns:
            sources = [("Delivery Note", name, "project", "custom_division") for name in set(dns)]
        else:
            sources = [("Sales Order", r.sales_order, "project", "custom_division")
                       for r in doc.items if r.sales_order]
    elif doc.doctype == "Supplier Quotation":
        sources = [("Material Request", r.material_request, "custom_project", "custom_division")
                   for r in doc.items if r.material_request]
    elif doc.doctype == "Purchase Order":
        for r in doc.items:
            if r.supplier_quotation:
                sources.append(("Supplier Quotation", r.supplier_quotation, "project", "custom_division"))
            elif r.material_request:
                sources.append(("Material Request", r.material_request, "custom_project", "custom_division"))
    elif doc.doctype == "Purchase Receipt":
        sources = [("Purchase Order", r.purchase_order, "project", "custom_division")
                   for r in doc.items if r.purchase_order]
    elif doc.doctype == "Purchase Invoice":
        for r in doc.items:
            if r.purchase_receipt:
                sources.append(("Purchase Receipt", r.purchase_receipt, "project", "custom_division"))
            elif r.purchase_order:
                sources.append(("Purchase Order", r.purchase_order, "project", "custom_division"))
    elif doc.doctype == "Payment Entry":
        sources = [(r.reference_doctype, r.reference_name, "project", "custom_division")
                   for r in doc.references
                   if r.reference_doctype in ("Sales Invoice", "Purchase Invoice") and r.reference_name]
    return list(dict.fromkeys(sources))


def _resolve_project(val):
    if not val:
        return ""
    if frappe.db.exists("Project", val):
        return val
    return frappe.db.get_value("Project", {"project_name": val}, "name") or val


def validate_dimensions(doc, method=None):
    sources = _collect_sources(doc)
    if not sources:
        return

    projects, divisions = set(), set()
    for dt, name, p_field, d_field in sources:
        vals = frappe.db.get_value(dt, name, [p_field, d_field], as_dict=True) or {}
        p_val = vals.get(p_field) or ""
        if dt == "Material Request":
            p_val = _resolve_project(p_val)
        projects.add(p_val)
        divisions.add(vals.get(d_field) or "")

    if len(projects) > 1:
        frappe.throw("Linked source documents have different Project values.")
    if len(divisions) > 1:
        frappe.throw("Linked source documents have different Division values.")

    expected_project = next(iter(projects))
    expected_division = next(iter(divisions))

    if expected_project and doc.project != expected_project:
        frappe.throw(f"Project must match source document ({expected_project}).")
    if expected_division and doc.custom_division != expected_division:
        frappe.throw(f"Division must match source document ({expected_division}).")