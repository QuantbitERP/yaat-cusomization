(function () {
	const SOURCE_FIELDS = {
		"Purchase Invoice": {
			project: "project",
			division: "custom_division",
		},
		"Sales Invoice": {
			project: "project",
			division: "custom_division",
		},
	};

	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const references = (frm.doc.references || []).filter(
			(reference) => SOURCE_FIELDS[reference.reference_doctype] && reference.reference_name
		);
		if (!references.length) return;

		const source_docs = await Promise.all(
			references.map(async (reference) => {
				const fields = SOURCE_FIELDS[reference.reference_doctype];
				const result = await frappe.db.get_value(reference.reference_doctype, reference.reference_name, [
					fields.project,
					fields.division,
				]);
				return {
					project: result.message?.[fields.project] || "",
					division: result.message?.[fields.division] || "",
				};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		function get_consistent_value(fieldname, label) {
			const values = [...new Set(source_docs.map((source) => source[fieldname]))];
			if (values.length > 1) {
				throw new Error(`Referenced invoices have different ${label} values.`);
			}
			return values[0] || "";
		}

		await Promise.all([
			frm.set_value("project", get_consistent_value("project", "Project")),
			frm.set_value("custom_division", get_consistent_value("division", "Division")),
		]);
	}

	function sync_dimensions(frm) {
		fetch_dimensions(frm).catch((error) => {
			console.error("Could not fetch Project and Division from the referenced invoice.", error);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Payment Entry", {
		refresh(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Payment Entry Reference", {
		references_add(frm) {
			sync_dimensions(frm);
		},
		references_remove(frm) {
			sync_dimensions(frm);
		},
		reference_doctype(frm) {
			sync_dimensions(frm);
		},
		reference_name(frm) {
			sync_dimensions(frm);
		},
	});
})();
