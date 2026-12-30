
frappe.ui.form.on("Project", {

    refresh: function(frm) {

        // Do not show buttons for a new, unsaved Project
        if (frm.is_new()) {
            return;
        }

        // 1. Create Material Request
        frm.add_custom_button(
            __("Material Request"),
            function() {

                frappe.new_doc("Material Request", {
                    custom_project: frm.doc.name,
                    custom_division: frm.doc.custom_division
                });

            },
            __("Create")
        );

        // 2. Create Stock Entry
        frm.add_custom_button(
            __("Stock Entry"),
            function() {

                frappe.new_doc("Stock Entry", {
                    project: frm.doc.name,
                    custom_division: frm.doc.custom_division
                });

            },
            __("Create")
        );

        // 3. Create Sales Invoice
        frm.add_custom_button(
            __("Sales Invoice"),
            function() {

                frappe.new_doc("Sales Invoice", {
                    project: frm.doc.name,
                    custom_division: frm.doc.custom_division
                });

            },
            __("Create")
        );

        // 4. Create Delivery Note
        frm.add_custom_button(
            __("Delivery Note"),
            function() {

                frappe.new_doc("Delivery Note", {
                    project: frm.doc.name,
                    custom_division: frm.doc.custom_division
                });

            },
            __("Create")
        );

    }

});
