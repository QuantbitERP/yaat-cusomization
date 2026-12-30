frappe.ui.form.on("Material Request", {
    custom_project: function(frm) {
        set_project_and_division(frm);
    },

    custom_division: function(frm) {
        set_project_and_division(frm);
    },

    refresh: function(frm) {
        set_project_and_division(frm);
    }
});

frappe.ui.form.on("Material Request Item", {
    items_add: function(frm, cdt, cdn) {
        frappe.model.set_value(cdt, cdn, "project", frm.doc.custom_project || "");
        frappe.model.set_value(cdt, cdn, "custom_division", frm.doc.custom_division || "");
    }
});


function set_project_and_division(frm) {

    if (!frm.doc.items || !frm.doc.items.length) {
        return;
    }

    frm.doc.items.forEach(function(row) {

        frappe.model.set_value(
            row.doctype,
            row.name,
            "project",
            frm.doc.custom_project || ""
        );

        frappe.model.set_value(
            row.doctype,
            row.name,
            "custom_division",
            frm.doc.custom_division || ""
        );

    });

}