
frappe.ui.form.on("Quotation", {

    refresh: function(frm) {

        if (frm.is_new()) {
            return;
        }

        frm.add_custom_button(
            __("Create Project"),
            function() {

                frappe.model.open_mapped_doc({
                    method: "quantbit_yaat_customization.quantbit_yaat_customization.api.create_project_from_quotation.make_project",
                    frm: frm
                });

            },
            __("Create")
        );

    }

});
