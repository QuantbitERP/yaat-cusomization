// Copyright (c) 2026, Quantbit Technologies PVT Ltd and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Estimation", {
// 	refresh(frm) {

// 	},
// });
frappe.ui.form.on("Estimation", {

    refresh: function(frm) {

        // Do not show buttons for a new, unsaved Estimation
        if (frm.is_new()) {
            return;
        }

        // Show previously created Quotations
        if (frm.doc.custom_quotations && frm.doc.custom_quotations.length) {

            frm.add_custom_button(
                __("View Quotations"),
                function() {

                    frappe.set_route(
                        "Form",
                        "Estimation",
                        frm.doc.name
                    );

                },
                __("Actions")
            );

        }

        // Allow creating multiple Quotations
        frm.add_custom_button(
            __("Create Quotation"),
            function() {

                frappe.model.open_mapped_doc({
                    method: "quantbit_yaat_customization.quantbit_yaat_customization.api.create_quotation_from_estimation.make_quotation",
                    frm: frm
                });

            },
            __("Create")
        );

    }

});