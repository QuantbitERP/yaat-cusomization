frappe.ui.form.on("Opportunity", {

    party_name: function(frm) {
        fetch_division_from_lead(frm);
    },

    opportunity_from: function(frm) {
        fetch_division_from_lead(frm);
    },

    refresh: function(frm) {

        if (frm.is_new()) {
            return;
        }

        // Open previously created Estimations
        if (frm.doc.custom_estimations && frm.doc.custom_estimations.length) {

            frm.add_custom_button(
                __("View Estimations"),
                function() {

                    // Navigate to the Estimations child table
                    frappe.set_route(
                        "Form",
                        "Opportunity",
                        frm.doc.name
                    );

                },
                __("Actions")
            );

        }

        // Allow creating multiple Estimations
        if (frm.doc.opportunity_from && frm.doc.party_name) {

            frm.add_custom_button(
                __("Create Estimation"),
                function() {

                    frappe.model.open_mapped_doc({
                        method: "quantbit_yaat_customization.quantbit_yaat_customization.api.create_estimation_from_quotation.make_estimation",
                        frm: frm
                    });

                },
                __("Create")
            );
        }
    }
});


function fetch_division_from_lead(frm) {

    if (frm.doc.opportunity_from === "Lead" && frm.doc.party_name) {

        frappe.db.get_value(
            "Lead",
            frm.doc.party_name,
            "custom_division"
        ).then(r => {

            if (r.message) {
                frm.set_value("custom_division", r.message.custom_division);
            }

        });

    } else {
        frm.set_value("custom_division", "");
    }
}