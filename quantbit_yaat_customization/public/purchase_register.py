import frappe
from frappe import _
from frappe.desk.query_report import get_column_as_dict, run as original_run


JOB_DETAILS_FIELD = "job_details"
JOB_DETAILS_COLUMN = {
	"fieldname": JOB_DETAILS_FIELD,
	"fieldtype": "Data",
	"width": 260,
}


@frappe.whitelist()
@frappe.read_only()
def run(
	report_name: str,
	filters: str | dict | None = None,
	user: str | None = None,
	ignore_prepared_report: bool = False,
	custom_columns: str | list | None = None,
	is_tree: bool = False,
	parent_field: str | None = None,
	are_default_filters: bool = True,
	js_filters: str | list | None = None,
) -> dict:
	response = original_run(
		report_name=report_name,
		filters=filters,
		user=user,
		ignore_prepared_report=ignore_prepared_report,
		custom_columns=custom_columns,
		is_tree=is_tree,
		parent_field=parent_field,
		are_default_filters=are_default_filters,
		js_filters=js_filters,
	)

	return add_job_details(report_name, response)


def add_job_details(report_name: str, response: dict) -> dict:
	if report_name != "Purchase Register" or not isinstance(response, dict):
		return response

	columns = response.get("columns")
	rows = response.get("result")
	if not isinstance(columns, list) or not isinstance(rows, list):
		return response

	column_dicts = [get_column_as_dict(column) for column in columns]
	job_index = next(
		(
			index
			for index, column in enumerate(column_dicts)
			if column.get("fieldname") in {"project", "job"}
		),
		None,
	)
	if job_index is None:
		return response

	job_column = column_dicts[job_index]
	doctype = job_column.get("options") or ("Project" if job_column["fieldname"] == "project" else "Job")
	has_details_column = any(column.get("fieldname") == JOB_DETAILS_FIELD for column in column_dicts)
	if not has_details_column:
		details_index = job_index + 1
		columns.insert(details_index, {"label": _("Job Details"), **JOB_DETAILS_COLUMN})
	else:
		details_index = next(
			index
			for index, column in enumerate(column_dicts)
			if column.get("fieldname") == JOB_DETAILS_FIELD
		)

	job_names = set()
	for row in rows:
		job_value = row.get(job_column["fieldname"]) if isinstance(row, dict) else None
		if isinstance(row, (list, tuple)) and len(row) > job_index:
			job_value = row[job_index]
		if job_value:
			job_names.update(name.strip() for name in str(job_value).split(",") if name.strip())

	job_details = {}
	if job_names:
		job_details = {
			job.name: job
			for job in frappe.get_list(
				doctype,
				filters={"name": ["in", sorted(job_names)]},
				fields=["name", "custom_division", "expected_start_date", "expected_end_date"],
			)
		}

	for row_index, row in enumerate(rows):
		job_value = row.get(job_column["fieldname"]) if isinstance(row, dict) else None
		if isinstance(row, (list, tuple)) and len(row) > job_index:
			job_value = row[job_index]

		details = []
		if job_value:
			for name in (name.strip() for name in str(job_value).split(",")):
				if not name:
					continue
				job = job_details.get(name)
				if not job:
					continue

				division = job.get("custom_division") or "-"
				start_date = job.get("expected_start_date") or "-"
				end_date = job.get("expected_end_date") or "-"
				details.append(
					f"{_('Division')}: {division}, {_('Start Date')}: {start_date}, "
					f"{_('End Date')}: {end_date}"
				)

		details_value = "; ".join(details)
		if isinstance(row, dict):
			row[JOB_DETAILS_FIELD] = details_value
		elif isinstance(row, (list, tuple)):
			row = list(row)
			if has_details_column:
				row[details_index] = details_value
			else:
				row.insert(details_index, details_value)
			rows[row_index] = row

	return response
