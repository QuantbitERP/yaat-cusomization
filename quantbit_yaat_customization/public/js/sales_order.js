(function () {
	async function fetch_dimensions(frm) {
		if (frm.doc.docstatus > 0) return;

		const request_id = (frm.dimensions_request_id || 0) + 1;
		frm.dimensions_request_id = request_id;

		const quotation_names = [
			...new Set((frm.doc.items || []).map((item) => item.prevdoc_docname).filter(Boolean)),
		];
		if (!quotation_names.length) return;

		const source_fields = {
			project: "custom_project",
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

		const quotations = await Promise.all(
			quotation_names.map(async (name) => {
				const result = await frappe.db.get_value("Quotation", name, [
					source_fields.project,
					source_fields.division,
				]);
				return result.message || {};
			})
		);

		if (frm.dimensions_request_id !== request_id) return;

		const get_value = (dimension) => {
			const fieldname = source_fields[dimension];
			const values = [...new Set(quotations.map((quotation) => quotation[fieldname] || ""))];
			if (values.length > 1) {
				throw new Error(`Linked Quotations have different ${dimension} values.`);
			}
			return values[0] || "";
		};
		
		let project_value = get_value("project");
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

		const division_value = get_value("division");
		const updates = [];

		if (project_value && frm.doc[target_fields.project] !== project_value) {
			updates.push(frm.set_value(target_fields.project, project_value));
		}
		if (division_value && frm.doc[target_fields.division] !== division_value) {
			updates.push(frm.set_value(target_fields.division, division_value));
		}

		await Promise.all(updates);
	}

	function sync_dimensions(frm) {
		fetch_dimensions(frm).catch((error) => {
			console.error("Could not fetch Project and Division from the linked Quotation.", error);
			frappe.msgprint({
				title: __("Could not fetch Project and Division"),
				message: __(error.message),
				indicator: "red",
			});
		});
	}

	frappe.ui.form.on("Sales Order", {
		refresh(frm) {
			sync_dimensions(frm);
		},
	});

	frappe.ui.form.on("Sales Order Item", {
		prevdoc_docname(frm) {
			sync_dimensions(frm);
		},
	});
})();
