import html
import json
import os
import re
from collections import defaultdict
from urllib.parse import urlparse

import frappe
from frappe import _
from frappe.desk.query_report import get_report_doc
from frappe.desk.query_report import get_script as frappe_get_script
from frappe.utils import cint, date_diff, flt, formatdate, get_url_to_form, nowdate, strip_html_tags

from erpnext.accounts.report.utils import validate_date_range
from erpnext.buying.report.supplier_quotation_comparison.supplier_quotation_comparison import (
	get_data,
	get_order_status,
	get_price_per_stock_unit,
	validate_filters,
)

TARGET_REPORT = "Supplier Quotation Comparison"


@frappe.whitelist()
@frappe.read_only()
def get_script(report_name: str):
	result = frappe_get_script(report_name)

	try:
		report = get_report_doc(report_name)
		is_target = report.name == TARGET_REPORT or (
			report.report_type == "Custom Report" and report.reference_report == TARGET_REPORT
		)
	except Exception:
		is_target = report_name == TARGET_REPORT

	if is_target:
		js_path = frappe.get_app_path(
			"quantbit_yaat_customization", "public", "js", "supplier_quotation_comparison.js"
		)
		if os.path.exists(js_path):
			with open(js_path) as f:
				custom_js = f.read()
			result["script"] = (
				(result.get("script") or "")
				+ "\n\n"
				+ custom_js
				+ "\n\n//# sourceURL=quantbit_supplier_quotation_comparison.js"
			)

	return result


@frappe.whitelist()
@frappe.read_only()
def get_comparison_html(filters):
	if isinstance(filters, str):
		filters = json.loads(filters)
	filters = frappe._dict(filters or {})

	if not filters.get("company") or not filters.get("from_date") or not filters.get("to_date"):
		frappe.throw(_("Company, From Date, and To Date are required."))

	validate_date_range(filters)
	validate_filters(filters)

	raw_rows = get_data(filters)
	company_currency = frappe.get_cached_value("Company", filters.get("company"), "default_currency")
	precision = get_display_precision()

	table_data = build_comparison_matrix(raw_rows, company_currency, precision)
	rendered_html = render_comparison_html(table_data, filters, company_currency)

	return {
		"html": rendered_html,
		"suppliers": [s["label"] for s in table_data["supplier_groups"]],
		"quotation_count": len(table_data["columns"]),
		"row_count": len(table_data["rows"]),
		"company_currency": company_currency,
		"precision": precision,
	}


def get_display_precision():
	currency_precision = frappe.db.get_default("currency_precision")
	if currency_precision not in (None, ""):
		return cint(currency_precision)
	float_precision = frappe.db.get_default("float_precision")
	if float_precision not in (None, ""):
		return cint(float_precision)
	return 2


def build_comparison_matrix(raw_rows, company_currency, precision=2):
	if not raw_rows:
		return {
			"supplier_groups": [],
			"columns": [],
			"rows": [],
			"precision": precision,
			"company_currency": company_currency,
		}

	item_codes = list({r.get("item_code") for r in raw_rows if r.get("item_code")})
	supplier_ids = list({r.get("supplier_name") for r in raw_rows if r.get("supplier_name")})
	sq_names = list({r.get("parent") for r in raw_rows if r.get("parent")})

	# Fetch Item master metadata (name & description fallback)
	item_meta = {}
	if item_codes:
		for item in frappe.get_all(
			"Item",
			filters={"name": ["in", item_codes]},
			fields=["name", "item_name", "description"],
		):
			item_meta[item.name] = item

	# Fetch Supplier display names
	supplier_display_map = {}
	if supplier_ids:
		for sup in frappe.get_all(
			"Supplier",
			filters={"name": ["in", supplier_ids]},
			fields=["name", "supplier_name"],
		):
			supplier_display_map[sup.name] = sup.supplier_name or sup.name

	# Fetch Supplier Quotation Item descriptions (preserving line-level overrides)
	sq_item_desc_map = {}
	if sq_names and item_codes:
		for d in frappe.get_all(
			"Supplier Quotation Item",
			filters={"parent": ["in", sq_names], "item_code": ["in", item_codes]},
			fields=["parent", "item_code", "qty", "uom", "item_name", "description"],
			order_by="idx asc",
		):
			desc_key = (d.parent, d.item_code, flt(d.qty), (d.uom or "").strip())
			sq_item_desc_map.setdefault(desc_key, []).append(d)

	# Build unique quotation columns grouped under each supplier (no quotations merged or dropped)
	supplier_order = []
	supplier_quotations = defaultdict(list)
	columns_by_sq = {}
	rows_map = {}
	sq_row_occurrences = defaultdict(int)

	for data in raw_rows:
		supplier_id = data.get("supplier_name")
		sq_name = data.get("parent")
		if not supplier_id or not sq_name:
			continue

		if supplier_id not in supplier_quotations:
			supplier_order.append(supplier_id)

		if sq_name not in columns_by_sq:
			col_info = {
				"supplier_id": supplier_id,
				"supplier_label": supplier_display_map.get(supplier_id, supplier_id),
				"quotation": sq_name,
				"currency": data.get("currency") or company_currency,
				"order_status": get_order_status(data.get("supplier_quotation_status")),
				"valid_till": data.get("valid_till"),
				"valid_till_class": get_valid_till_class(data.get("valid_till")),
				"total_base_amount": 0.0,
				"quoted_count": 0,
			}
			columns_by_sq[sq_name] = col_info
			supplier_quotations[supplier_id].append(col_info)

		item_code = data.get("item_code") or ""
		qty = flt(data.get("qty"))
		stock_qty = flt(data.get("stock_qty"))
		uom = (data.get("uom") or "").strip()
		stock_uom = (data.get("stock_uom") or "").strip()
		conversion_factor = flt(data.get("conversion_factor")) or 1

		# Track occurrence within the same quotation so duplicate lines are never overwritten
		occ_key = (sq_name, item_code, qty, uom)
		occ_idx = sq_row_occurrences[occ_key]
		sq_row_occurrences[occ_key] += 1

		row_key = (item_code, qty, uom, occ_idx)
		if row_key not in rows_map:
			desc_list = sq_item_desc_map.get((sq_name, item_code, qty, uom)) or []
			sq_item = desc_list[occ_idx] if occ_idx < len(desc_list) else (desc_list[0] if desc_list else None)
			master_item = item_meta.get(item_code) or {}
			item_name, description = resolve_item_text(item_code, sq_item, master_item)
			rows_map[row_key] = {
				"item_code": item_code,
				"item_name": item_name,
				"description": description,
				"qty": qty,
				"qty_display": format_qty(qty, precision),
				"uom": uom,
				"stock_qty": stock_qty,
				"stock_qty_display": format_qty(stock_qty, precision),
				"stock_uom": stock_uom,
				"conversion_factor": conversion_factor,
				"quotes": {},
			}

		currency = data.get("currency") or company_currency
		rate = flt(data.get("rate"))
		amount = flt(data.get("amount"))
		base_rate = flt(data.get("base_rate"))
		base_amount = flt(data.get("base_amount"))
		price_per_unit = get_price_per_stock_unit(amount, rate, data)
		base_price_per_unit = get_price_per_stock_unit(base_amount, base_rate, data)

		quote_entry = {
			"quotation": sq_name,
			"currency": currency,
			"price_list_currency": data.get("price_list_currency"),
			"company_currency": company_currency,
			"qty": qty,
			"stock_qty": stock_qty,
			"stock_qty_display": format_qty(stock_qty, precision),
			"uom": uom,
			"stock_uom": stock_uom,
			"conversion_factor": conversion_factor,
			"rate": rate,
			"rate_display": format_number(rate, precision),
			"amount": amount,
			"amount_display": format_number(amount, precision),
			"base_rate": base_rate,
			"base_rate_display": format_number(base_rate, precision),
			"base_amount": base_amount,
			"base_amount_display": format_number(base_amount, precision),
			"price_per_unit": price_per_unit,
			"price_per_unit_display": format_number(price_per_unit, precision),
			"base_price_per_unit": base_price_per_unit,
			"base_price_per_unit_display": format_number(base_price_per_unit, precision),
			"lead_time_days": data.get("lead_time_days"),
			"request_for_quotation": data.get("request_for_quotation"),
			"order_status": get_order_status(data.get("supplier_quotation_status")),
			"valid_till": data.get("valid_till"),
			"is_lowest": False,
		}

		rows_map[row_key]["quotes"][sq_name] = quote_entry
		columns_by_sq[sq_name]["total_base_amount"] += base_amount
		columns_by_sq[sq_name]["quoted_count"] += 1

	# Flatten columns ordered by supplier group
	supplier_groups = []
	columns = []
	for supplier_id in supplier_order:
		sq_list = supplier_quotations[supplier_id]
		supplier_groups.append(
			{
				"id": supplier_id,
				"label": supplier_display_map.get(supplier_id, supplier_id),
				"colspan": len(sq_list),
			}
		)
		columns.extend(sq_list)

	# Number rows and highlight lowest base_price_per_unit per row (matching ERPNext comparison)
	rows = list(rows_map.values())
	for idx, row in enumerate(rows, start=1):
		row["sno"] = idx
		if row["quotes"]:
			min_price = min(q["base_price_per_unit"] for q in row["quotes"].values())
			for q in row["quotes"].values():
				if q["base_price_per_unit"] == min_price:
					q["is_lowest"] = True

	# Highlight lowest total only among complete quotations (all items quoted) when >1 exist
	total_rows = len(rows)
	complete_cols = [c for c in columns if total_rows > 0 and c["quoted_count"] == total_rows]
	for col in columns:
		col["is_lowest_total"] = False
	if len(complete_cols) > 1:
		min_total = min(c["total_base_amount"] for c in complete_cols)
		for col in complete_cols:
			if col["total_base_amount"] == min_total:
				col["is_lowest_total"] = True

	return {
		"supplier_groups": supplier_groups,
		"columns": columns,
		"rows": rows,
		"precision": precision,
		"company_currency": company_currency,
	}


def get_valid_till_class(valid_till):
	if not valid_till:
		return ""
	diff = date_diff(valid_till, nowdate())
	if diff <= 1:
		return "sqc-valid-danger"
	if diff <= 7:
		return "sqc-valid-warning"
	return ""


def resolve_item_text(item_code, sq_item=None, master_item=None):
	raw_name = (sq_item.get("item_name") if sq_item else None) or (
		master_item.get("item_name") if master_item else None
	)
	raw_desc = (sq_item.get("description") if sq_item else None) or (
		master_item.get("description") if master_item else None
	)

	item_name = clean_text(raw_name)
	description = clean_text(raw_desc)
	if not description:
		description = item_name or item_code
	return item_name, description


def clean_text(value):
	if not value:
		return ""
	text = strip_html_tags(str(value))
	text = html.unescape(text)
	return re.sub(r"\s+", " ", text).strip()


def format_qty(qty, precision=2):
	value = flt(qty)
	if value == int(value):
		return f"{int(value):,}"
	return f"{value:,.{precision}f}".rstrip("0").rstrip(".")


def format_number(value, precision=2):
	return f"{flt(value):,.{precision}f}"


def form_path(doctype, name):
	if not name:
		return ""
	try:
		return urlparse(get_url_to_form(doctype, name)).path
	except Exception:
		return ""


def link_html(doctype, name, label=None, css_class="sqc-link"):
	if not name:
		return ""
	display = label if label is not None else name
	href = form_path(doctype, name)
	if not href:
		return html.escape(str(display))
	return (
		f'<a class="{css_class}" href="{html.escape(href)}" target="_blank" rel="noopener">'
		f"{html.escape(str(display))}</a>"
	)


def get_comparison_styles():
	return """
	.sqc-preview-wrapper {
		width: 100%;
		overflow-x: auto;
		background: #ffffff;
		padding: 4px;
		font-family: Calibri, Arial, Helvetica, sans-serif;
		color: #000000;
	}
	.sqc-report-header {
		margin-bottom: 10px;
	}
	.sqc-report-title {
		font-size: 16px;
		font-weight: 700;
		margin: 0 0 4px 0;
		color: #000000;
	}
	.sqc-filter-bar {
		display: flex;
		flex-wrap: wrap;
		gap: 6px 16px;
		font-size: 12px;
		color: #333333;
	}
	.sqc-filter-item strong {
		color: #000000;
	}
	.sqc-preview-table {
		width: 100%;
		border-collapse: collapse;
		font-family: Calibri, Arial, Helvetica, sans-serif;
		font-size: 12.5px;
		color: #000000;
		background: #ffffff;
		border: 1.5px solid #000000;
	}
	.sqc-preview-table th,
	.sqc-preview-table td {
		border: 1px solid #000000;
		padding: 6px 8px;
		vertical-align: middle;
	}
	.sqc-preview-table thead th {
		font-weight: 700;
		background-color: #ffffff;
		color: #000000;
		line-height: 1.3;
	}
	.sqc-preview-table thead tr.sqc-sub-header th {
		font-weight: 400;
		font-size: 11px;
		background-color: #f9f9f9;
		text-align: center;
		padding: 5px 6px;
		line-height: 1.35;
	}
	.sqc-col-sno {
		text-align: center;
		width: 46px;
		white-space: nowrap;
	}
	.sqc-col-desc {
		text-align: left;
		min-width: 240px;
		line-height: 1.35;
	}
	.sqc-item-code {
		font-weight: 700;
		font-size: 12px;
		margin-bottom: 2px;
	}
	.sqc-item-desc {
		font-size: 12px;
		color: #111111;
	}
	.sqc-item-name {
		font-size: 11px;
		color: #555555;
		margin-top: 1px;
	}
	.sqc-col-qty-header {
		text-align: center;
		white-space: nowrap;
	}
	.sqc-col-qty {
		text-align: right;
		white-space: nowrap;
		width: 64px;
		font-variant-numeric: tabular-nums;
	}
	.sqc-col-uom {
		text-align: right;
		white-space: nowrap;
		width: 68px;
	}
	.sqc-col-supplier-header {
		text-align: center;
		min-width: 135px;
		word-wrap: break-word;
		overflow-wrap: break-word;
	}
	.sqc-col-price {
		text-align: right;
		white-space: nowrap;
		font-variant-numeric: tabular-nums;
		vertical-align: top;
	}
	.sqc-rate-main {
		font-size: 13px;
		font-weight: 700;
		color: #000000;
	}
	.sqc-quote-meta {
		font-size: 10.5px;
		color: #444444;
		line-height: 1.35;
		margin-top: 2px;
	}
	.sqc-quote-meta strong {
		color: #222222;
		font-weight: 600;
	}
	.sqc-lowest-price {
		background-color: #ffff4d !important;
		-webkit-print-color-adjust: exact;
		print-color-adjust: exact;
	}
	.sqc-valid-warning {
		color: #b45309;
		font-weight: 600;
	}
	.sqc-valid-danger {
		color: #c62828;
		font-weight: 700;
	}
	.sqc-link {
		color: #111111;
		text-decoration: underline;
		text-decoration-color: rgba(0, 0, 0, 0.35);
	}
	.sqc-link:hover {
		color: #000000;
		text-decoration-color: #000000;
	}
	.sqc-preview-table tfoot td {
		background-color: #f7f7f7;
		font-weight: 700;
		padding: 6px 8px;
		font-variant-numeric: tabular-nums;
	}
	.sqc-footer-label {
		text-align: right;
	}
	.sqc-footer-val {
		text-align: right;
		white-space: nowrap;
	}
	.sqc-legend {
		display: flex;
		flex-wrap: wrap;
		gap: 8px 18px;
		margin-top: 8px;
		font-size: 11px;
		color: #333333;
		align-items: center;
	}
	.sqc-legend-item {
		display: inline-flex;
		align-items: center;
		gap: 6px;
	}
	.sqc-swatch {
		display: inline-block;
		width: 12px;
		height: 12px;
		border: 1px solid #000000;
		-webkit-print-color-adjust: exact;
		print-color-adjust: exact;
	}
	.sqc-swatch-yellow { background-color: #ffff4d; }
	.sqc-swatch-orange { background-color: #d97706; border-color: #b45309; }
	.sqc-swatch-red { background-color: #c62828; border-color: #991b1b; }
	.sqc-empty-state {
		padding: 28px 16px;
		text-align: center;
		color: #555555;
		font-family: Calibri, Arial, Helvetica, sans-serif;
		font-size: 14px;
	}
	@media print {
		body {
			margin: 10mm;
			-webkit-print-color-adjust: exact;
			print-color-adjust: exact;
		}
		.sqc-preview-wrapper {
			overflow: visible;
			padding: 0;
		}
		.sqc-preview-table {
			font-size: 10.5px;
		}
		.sqc-preview-table th,
		.sqc-preview-table td {
			padding: 4px 5px;
		}
		.sqc-lowest-price {
			background-color: #ffff4d !important;
		}
		.sqc-link {
			text-decoration: none;
			color: #000000;
		}
	}
	"""


def render_filter_summary(filters, company_currency):
	parts = [
		(_("Company"), filters.get("company")),
		(
			_("Period"),
			f"{formatdate(filters.get('from_date'))} {_('to')} {formatdate(filters.get('to_date'))}",
		),
		(_("Currency"), company_currency),
	]
	if filters.get("status"):
		parts.append((_("Status"), filters.get("status")))
	if filters.get("order_status"):
		parts.append((_("Order Status"), filters.get("order_status")))
	if filters.get("request_for_quotation"):
		parts.append((_("RFQ"), filters.get("request_for_quotation")))
	if filters.get("item_code"):
		parts.append((_("Item"), filters.get("item_code")))
	if filters.get("supplier"):
		sup_val = filters.get("supplier")
		if isinstance(sup_val, (list, tuple)):
			sup_val = ", ".join(sup_val)
		if sup_val:
			parts.append((_("Supplier"), sup_val))
	if filters.get("supplier_quotation"):
		sq_val = filters.get("supplier_quotation")
		if isinstance(sq_val, (list, tuple)):
			sq_val = ", ".join(sq_val)
		if sq_val:
			parts.append((_("Quotation"), sq_val))
	if filters.get("include_expired"):
		parts.append((_("Include Expired"), _("Yes")))

	items = [
		f'<span class="sqc-filter-item"><strong>{html.escape(label)}:</strong> {html.escape(str(val))}</span>'
		for label, val in parts
		if val
	]
	return f'<div class="sqc-filter-bar">{"".join(items)}</div>'


def render_comparison_html(table_data, filters, company_currency):
	supplier_groups = table_data["supplier_groups"]
	columns = table_data["columns"]
	rows = table_data["rows"]
	precision = table_data["precision"]
	styles = get_comparison_styles()

	header_block = (
		'<div class="sqc-report-header">'
		f'<h4 class="sqc-report-title">{html.escape(_("Supplier Quotation Comparison"))}</h4>'
		f"{render_filter_summary(filters, company_currency)}"
		"</div>"
	)

	if not rows or not columns:
		return (
			f"<style>{styles}</style>"
			'<div class="sqc-preview-wrapper">'
			f"{header_block}"
			f'<div class="sqc-empty-state">{html.escape(_("No Supplier Quotation records found for the selected filters."))}</div>'
			"</div>"
		)

	# Header Row 1: SNO, Item Description, QTY (colspan 2), Supplier groups
	header_row_1 = [
		f'<th class="sqc-col-sno" rowspan="2">{html.escape(_("SNO"))}</th>',
		f'<th class="sqc-col-desc" rowspan="2">{html.escape(_("Item Description"))}</th>',
		f'<th class="sqc-col-qty-header" colspan="2" rowspan="2">{html.escape(_("QTY"))}</th>',
	]
	for group in supplier_groups:
		header_row_1.append(
			f'<th class="sqc-col-supplier-header" colspan="{group["colspan"]}">'
			f'{link_html("Supplier", group["id"], group["label"])}</th>'
		)

	# Header Row 2: Quotation details under each supplier
	header_row_2 = []
	for col in columns:
		meta_lines = [f"<div><strong>{link_html('Supplier Quotation', col['quotation'])}</strong></div>"]
		if col.get("currency") and col["currency"] != company_currency:
			meta_lines.append(f'<div>{html.escape(_("Currency"))}: {html.escape(col["currency"])}</div>')
		if col.get("order_status"):
			meta_lines.append(f'<div>{html.escape(col["order_status"])}</div>')
		if col.get("valid_till"):
			vt_cls = col["valid_till_class"]
			vt_text = html.escape(formatdate(col["valid_till"]))
			vt_html = f'<span class="{vt_cls}">{vt_text}</span>' if vt_cls else vt_text
			meta_lines.append(f'<div>{html.escape(_("Valid Till"))}: {vt_html}</div>')
		header_row_2.append(f"<th>{''.join(meta_lines)}</th>")

	# Body rows
	body_rows = []
	for row in rows:
		desc_parts = [f'<div class="sqc-item-code">{link_html("Item", row["item_code"])}</div>']
		if row["description"] and row["description"] != row["item_code"]:
			desc_parts.append(f'<div class="sqc-item-desc">{html.escape(row["description"])}</div>')
		if row["item_name"] and row["item_name"] not in (row["item_code"], row["description"]):
			desc_parts.append(f'<div class="sqc-item-name">{html.escape(row["item_name"])}</div>')

		uom_parts = [html.escape(row["uom"])]
		if row["stock_uom"] and row["stock_uom"] != row["uom"]:
			uom_parts.append(
				f'<div class="sqc-quote-meta">({html.escape(row["stock_qty_display"])} {html.escape(row["stock_uom"])})</div>'
			)

		cells = [
			f'<td class="sqc-col-sno">{row["sno"]}</td>',
			f'<td class="sqc-col-desc">{"".join(desc_parts)}</td>',
			f'<td class="sqc-col-qty">{html.escape(row["qty_display"])}</td>',
			f'<td class="sqc-col-uom">{"".join(uom_parts)}</td>',
		]

		for col in columns:
			sq_name = col["quotation"]
			quote = row["quotes"].get(sq_name)
			if not quote:
				cells.append('<td class="sqc-col-price"></td>')
				continue

			cls = "sqc-col-price sqc-lowest-price" if quote["is_lowest"] else "sqc-col-price"
			meta_lines = []

			# Total amount in company currency
			meta_lines.append(
				f'<div><strong>{html.escape(_("Amt"))}:</strong> {html.escape(quote["base_amount_display"])}</div>'
			)

			# Price per stock unit if UOM differs from stock UOM
			if quote["stock_uom"] and quote["stock_uom"] != quote["uom"]:
				meta_lines.append(
					f'<div>{html.escape(_("Per"))} {html.escape(quote["stock_uom"])}: {html.escape(quote["base_price_per_unit_display"])}</div>'
				)

			# Foreign currency rate & amount if quotation currency differs from company currency
			if quote["currency"] and quote["currency"] != company_currency:
				cur = html.escape(quote["currency"])
				meta_lines.append(
					f'<div>{cur}: {html.escape(quote["rate_display"])} ({html.escape(_("Amt"))}: {html.escape(quote["amount_display"])})</div>'
				)
				if quote["stock_uom"] and quote["stock_uom"] != quote["uom"]:
					meta_lines.append(
						f'<div>{cur}/{html.escape(quote["stock_uom"])}: {html.escape(quote["price_per_unit_display"])}</div>'
					)

			if quote.get("lead_time_days"):
				meta_lines.append(
					f'<div>{html.escape(_("Lead Time"))}: {cint(quote["lead_time_days"])} {html.escape(_("days"))}</div>'
				)

			if quote.get("request_for_quotation"):
				meta_lines.append(
					f'<div>{html.escape(_("RFQ"))}: {link_html("Request for Quotation", quote["request_for_quotation"])}</div>'
				)

			cells.append(
				f'<td class="{cls}">'
				f'<div class="sqc-rate-main">{html.escape(quote["base_rate_display"])}</div>'
				f'<div class="sqc-quote-meta">{"".join(meta_lines)}</div>'
				"</td>"
			)

		body_rows.append(f"<tr>{''.join(cells)}</tr>")

	# Footer summary rows
	total_items = len(rows)
	count_cells = [
		f'<td class="sqc-footer-label" colspan="4">{html.escape(_("Quoted Items"))}</td>'
	]
	total_cells = [
		f'<td class="sqc-footer-label" colspan="4">{html.escape(_("Total Amount ({0})").format(company_currency or ""))}</td>'
	]
	for col in columns:
		count_cells.append(f'<td class="sqc-footer-val">{col["quoted_count"]} / {total_items}</td>')
		total_cls = "sqc-footer-val sqc-lowest-price" if col["is_lowest_total"] else "sqc-footer-val"
		total_cells.append(
			f'<td class="{total_cls}">{html.escape(format_number(col["total_base_amount"], precision))}</td>'
		)

	legend = (
		'<div class="sqc-legend">'
		f'<span class="sqc-legend-item"><span class="sqc-swatch sqc-swatch-yellow"></span>{html.escape(_("Lowest Price per Unit (Stock UOM) / Lowest Complete Total"))}</span>'
		f'<span class="sqc-legend-item"><span class="sqc-swatch sqc-swatch-orange"></span>{html.escape(_("Valid Till: Expires in a week or less"))}</span>'
		f'<span class="sqc-legend-item"><span class="sqc-swatch sqc-swatch-red"></span>{html.escape(_("Valid Till: Expires today or already expired"))}</span>'
		f'<span class="sqc-legend-item">{html.escape(_("Rates & Totals shown in {0}").format(company_currency or ""))}</span>'
		"</div>"
	)

	return (
		f"<style>{styles}</style>"
		'<div class="sqc-preview-wrapper">'
		f"{header_block}"
		'<table class="sqc-preview-table">'
		f'<thead><tr>{"".join(header_row_1)}</tr><tr class="sqc-sub-header">{"".join(header_row_2)}</tr></thead>'
		f'<tbody>{"".join(body_rows)}</tbody>'
		f'<tfoot><tr>{"".join(count_cells)}</tr><tr>{"".join(total_cells)}</tr></tfoot>'
		"</table>"
		f"{legend}"
		"</div>"
	)
