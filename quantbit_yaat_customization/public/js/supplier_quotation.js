(function () {
	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const material_request_names = [
			...new Set((frm.doc.items || []).map((item) => item.material_request).filter(Boolean)),
		];
		if (!material_request_names.length) return;

		const material_requests = await Promise.all(
			material_request_names.map(async (name) => {
				const result = await frappe.db.get_value("Material Request", name, [
					"custom_project",
					"custom_division",
				]);
				return result.message || {};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		function get_consistent_value(fieldname, label) {
			const values = [...new Set(material_requests.map((request) => request[fieldname] || ""))];
			if (values.length > 1) {
				throw new Error(`Linked Material Requests have different ${label} values.`);
			}
			return values[0] || "";
		}

		let project_value = get_consistent_value("custom_project", "Project");
		const division_value = get_consistent_value("custom_division", "Division");
		if (project_value) {
			let match = await frappe.db.get_value("Project", project_value, "name");
			if (!match.message?.name) {
				match = await frappe.db.get_value("Project", { project_name: project_value }, "name");
			}
			if (match.message?.name) {
				project_value = match.message.name;
			} else {
				throw new Error(`No Project found with name "${project_value}". Create the Project first.`);
			}
		}

		if (frm.dimensions_request_id !== request_id) return;

		await Promise.all([
			frm.set_value("project", project_value),
			frm.set_value("custom_division", division_value),
		]);
	}

	function sync_dimensions(frm) {
		fetch_dimensions(frm).catch((error) => {
			console.error("Could not fetch Project and Division from the linked Material Request.", error);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Supplier Quotation", {
		refresh(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Supplier Quotation Item", {
		items_add(frm) {
			sync_dimensions(frm);
		},
		items_remove(frm) {
			sync_dimensions(frm);
		},
		material_request(frm) {
			sync_dimensions(frm);
		},
	});
})();