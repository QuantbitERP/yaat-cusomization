(function () {
	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const items = frm.doc.items || [];
		const delivery_note_names = [
			...new Set(items.map((item) => item.delivery_note).filter(Boolean)),
		];
		const source_doctype = delivery_note_names.length ? "Delivery Note" : "Sales Order";
		const source_names =
			delivery_note_names.length > 0
				? delivery_note_names
				: [...new Set(items.map((item) => item.sales_order).filter(Boolean))];
		if (!source_names.length) return;

		const source_fields = {
			project: "project",
			division: "custom_division",
		};
		const target_fields = {
			project: "project",
			division: "custom_division",
		};

		for (const dimension of ["project", "division"]) {
			if (!source_fields[dimension] || !target_fields[dimension]) {
				throw new Error(`Could not find the ${dimension} field on the linked document.`);
			}
		}

		const source_docs = await Promise.all(
			source_names.map(async (name) => {
				const result = await frappe.db.get_value(source_doctype, name, [
					source_fields.project,
					source_fields.division,
				]);
				return result.message || {};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		const get_value = (dimension) => {
			const fieldname = source_fields[dimension];
			const values = [...new Set(source_docs.map((doc) => doc[fieldname] || ""))];
			if (values.length > 1) {
				throw new Error(`Linked ${source_doctype} records have different ${dimension} values.`);
			}
			return values[0] || "";
		};

		await Promise.all([
			frm.set_value(target_fields.project, get_value("project")),
			frm.set_value(target_fields.division, get_value("division")),
		]);
	}

	function sync_dimensions(frm) {
		fetch_dimensions(frm).catch((error) => {
			console.error("Could not fetch Project and Division from the linked sales document.", error);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Sales Invoice", {
		refresh(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Sales Invoice Item", {
		delivery_note(frm) {
			sync_dimensions(frm);
		},
		sales_order(frm) {
			sync_dimensions(frm);
		},
	});
})();
