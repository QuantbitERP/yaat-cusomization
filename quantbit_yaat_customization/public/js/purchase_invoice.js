(function () {
	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const source_docs = new Map();
		for (const item of frm.doc.items || []) {
			const source_doctype = item.purchase_receipt
				? "Purchase Receipt"
				: item.purchase_order
					? "Purchase Order"
					: null;
			const source_name = item.purchase_receipt || item.purchase_order;
			if (source_doctype && source_name) {
				source_docs.set(`${source_doctype}:${source_name}`, {
					doctype: source_doctype,
					name: source_name,
				});
			}
		}

		if (!source_docs.size) return;

		const dimensions = await Promise.all(
			[...source_docs.values()].map(async ({ doctype, name }) => {
				const result = await frappe.db.get_value(doctype, name, [
					"project",
					"custom_division",
				]);
				return result.message || {};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		function get_consistent_value(fieldname, label) {
			const values = [...new Set(dimensions.map((source) => source[fieldname] || ""))];
			if (values.length > 1) {
				throw new Error(`Linked Purchase Orders/Receipts have different ${label} values.`);
			}
			return values[0] || "";
		}

		await Promise.all([
			frm.set_value("project", get_consistent_value("project", "Project")),
			frm.set_value("custom_division", get_consistent_value("custom_division", "Division")),
		]);
	}

	function sync_dimensions(frm) {
		fetch_dimensions(frm).catch((error) => {
			console.error(
				"Could not fetch Project and Division from the linked Purchase Order or Receipt.",
				error
			);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Purchase Invoice", {
		refresh(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Purchase Invoice Item", {
		items_add(frm) {
			sync_dimensions(frm);
		},
		items_remove(frm) {
			sync_dimensions(frm);
		},
		purchase_order(frm) {
			sync_dimensions(frm);
		},
		purchase_receipt(frm) {
			sync_dimensions(frm);
		},
	});
})();
