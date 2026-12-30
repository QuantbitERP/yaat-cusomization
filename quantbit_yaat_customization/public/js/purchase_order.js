(function () {
	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const sources = new Map();
		for (const item of frm.doc.items || []) {
			const doctype = item.supplier_quotation
				? "Supplier Quotation"
				: item.material_request
					? "Material Request"
					: null;
			const name = item.supplier_quotation || item.material_request;
			if (doctype && name) {
				sources.set(`${doctype}:${name}`, { doctype, name });
			}
		}
		if (!sources.size) return;

		const source_docs = await Promise.all(
			[...sources.values()].map(async ({ doctype, name }) => {
				const project_field = doctype === "Material Request" ? "custom_project" : "project";
				const result = await frappe.db.get_value(doctype, name, [
					project_field,
					"custom_division",
				]);
				return {
					project: result.message?.[project_field] || "",
					custom_division: result.message?.custom_division || "",
					from_material_request: doctype === "Material Request",
				};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		function get_consistent_value(fieldname, label) {
			const values = [...new Set(source_docs.map((source) => source[fieldname] || ""))];
			if (values.length > 1) {
				throw new Error(`Linked source documents have different ${label} values.`);
			}
			return values[0] || "";
		}

		let project_value = get_consistent_value("project", "Project");
		const division_value = get_consistent_value("custom_division", "Division");

		if (project_value && source_docs.some((source) => source.from_material_request)) {
			let project = await frappe.db.get_value("Project", project_value, "name");
			if (!project.message?.name) {
				project = await frappe.db.get_value("Project", { project_name: project_value }, "name");
			}
			if (!project.message?.name) {
				throw new Error(`No Project found with name "${project_value}". Create the Project first.`);
			}
			project_value = project.message.name;
		}

		if (frm.dimensions_request_id !== request_id) return;

		await Promise.all([
			frm.set_value("project", project_value),
			frm.set_value("custom_division", division_value),
		]);
	}

	function sync_dimensions(frm) {
		fetch_dimensions(frm).catch((error) => {
			console.error("Could not fetch Project and Division from linked source documents.", error);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Purchase Order", {
		onload_post_render(frm) {
			sync_dimensions(frm);
		},
		refresh(frm) {
			sync_dimensions(frm);
		},
		items_add(frm) {
			sync_dimensions(frm);
		},
		items_remove(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Purchase Order Item", {
		supplier_quotation(frm) {
			sync_dimensions(frm);
		},
		material_request(frm) {
			sync_dimensions(frm);
		},
	});
})();
