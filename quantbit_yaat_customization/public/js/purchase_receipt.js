(function () {
	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const purchase_order_names = [
			...new Set((frm.doc.items || []).map((item) => item.purchase_order).filter(Boolean)),
		];
		if (!purchase_order_names.length) return;

		const purchase_orders = await Promise.all(
			purchase_order_names.map(async (name) => {
				const result = await frappe.db.get_value("Purchase Order", name, [
					"project",
					"custom_division",
				]);
				return result.message || {};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		function get_consistent_value(fieldname, label) {
			const values = [...new Set(purchase_orders.map((purchase_order) => purchase_order[fieldname] || ""))];
			if (values.length > 1) {
				throw new Error(`Linked Purchase Orders have different ${label} values.`);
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
			console.error("Could not fetch Project and Division from the linked Purchase Order.", error);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Purchase Receipt", {
		refresh(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Purchase Receipt Item", {
		items_add(frm) {
			sync_dimensions(frm);
		},
		items_remove(frm) {
			sync_dimensions(frm);
		},
		purchase_order(frm) {
			sync_dimensions(frm);
		},
	});
})();
