(function () {
	const report_name = "Supplier Quotation Comparison";
	const report_settings = frappe.query_reports[report_name];

	if (!report_settings || report_settings.__preview_html_patched) {
		return;
	}

	report_settings.__preview_html_patched = true;
	const original_onload = report_settings.onload;

	report_settings.onload = function (report) {
		if (typeof original_onload === "function") {
			original_onload.call(this, report);
		}

		// Reset HTML mode whenever report reloads
		report.__sqc_html_mode = false;
		report.__sqc_standard_stale = false;
		report.__sqc_last_html = "";
		if (report.$sqc_html_view) {
			report.$sqc_html_view.remove();
			report.$sqc_html_view = null;
		}

		patch_report_refresh(report);

		const $view_html_btn = report.page.add_inner_button(__("View in HTML"), () => {
			show_html_view(report, $view_html_btn, $view_std_btn, $print_btn);
		});

		const $view_std_btn = report.page.add_inner_button(__("View Standard Report"), () => {
			show_standard_report(report, $view_html_btn, $view_std_btn, $print_btn);
		});
		$view_std_btn.hide();

		const $print_btn = report.page.add_inner_button(__("Print HTML"), () => {
			if (report.__sqc_last_html) {
				print_comparison_html(report.__sqc_last_html);
			}
		});
		$print_btn.hide();

		report.__sqc_view_html_btn = $view_html_btn;
		report.__sqc_view_std_btn = $view_std_btn;
		report.__sqc_print_btn = $print_btn;
	};

	function patch_report_refresh(report) {
		if (report.__sqc_refresh_patched) {
			return;
		}
		report.__sqc_refresh_patched = true;

		const original_refresh = report.refresh.bind(report);
		report.refresh = function (have_filters_changed) {
			if (report.report_name !== report_name) {
				if (report.$sqc_html_view) {
					report.$sqc_html_view.hide();
				}
				report.__sqc_html_mode = false;
				return original_refresh(have_filters_changed);
			}

			if (report.__sqc_html_mode) {
				report.__sqc_standard_stale = true;
				load_inline_html(report);
				return;
			}

			return original_refresh(have_filters_changed);
		};
	}

	function ensure_html_container(report) {
		if (!report.$sqc_html_view) {
			report.$sqc_html_view = $(
				'<div class="sqc-inline-html-view" style="background:#ffffff; padding:12px; margin-top:4px; overflow-x:auto;"></div>'
			)
				.hide()
				.appendTo(report.page.main);
		}
		return report.$sqc_html_view;
	}

	function hide_standard_report(report) {
		report.$report && report.$report.hide();
		report.$chart && report.$chart.hide();
		report.$summary && report.$summary.hide();
		report.$report_message && report.$report_message.hide();
		report.$message && report.$message.hide();
		report.$loading && report.$loading.hide();
	}

	function show_html_view(report, $view_html_btn, $view_std_btn, $print_btn) {
		const filters = report.get_values();
		if (!filters) {
			return;
		}

		report.__sqc_html_mode = true;
		$view_html_btn.hide();
		$view_std_btn.show();
		$print_btn.show();

		hide_standard_report(report);
		ensure_html_container(report).show();

		load_inline_html(report);
	}

	function show_standard_report(report, $view_html_btn, $view_std_btn, $print_btn) {
		report.__sqc_html_mode = false;
		$view_html_btn.show();
		$view_std_btn.hide();
		$print_btn.hide();

		if (report.$sqc_html_view) {
			report.$sqc_html_view.hide();
		}

		if (report.__sqc_standard_stale) {
			report.__sqc_standard_stale = false;
			report.refresh();
			return;
		}

		if (report.data && report.data.length) {
			report.$report && report.$report.show();
			if (report.$chart && report.$chart.children().length) {
				report.$chart.show();
			}
			if (report.$summary && report.$summary.children().length) {
				report.$summary.show();
			}
			if (report.$report_message && report.$report_message.text().trim()) {
				report.$report_message.show();
			}
		} else {
			report.$message && report.$message.show();
		}
	}

	function load_inline_html(report) {
		const filters = report.get_values();
		if (!filters) {
			return;
		}

		const $container = ensure_html_container(report);
		hide_standard_report(report);
		$container.show();

		if (report.update_url_with_filters) {
			report.update_url_with_filters();
		}

		frappe.call({
			method: "quantbit_yaat_customization.quantbit_yaat_customization.api.supplier_quotation_comparison.get_comparison_html",
			args: { filters },
			freeze: true,
			freeze_message: __("Loading HTML view..."),
			callback: (r) => {
				if (!report.__sqc_html_mode || report.report_name !== report_name) {
					return;
				}
				const html_content = (r.message && r.message.html) || "";
				report.__sqc_last_html = html_content;
				hide_standard_report(report);
				$container.html(html_content).show();
			},
		});
	}

	function print_comparison_html(html_content) {
		const print_window = window.open("", "_blank");
		if (!print_window) {
			frappe.msgprint(__("Please allow pop-ups to print the report."));
			return;
		}

		print_window.document.open();
		print_window.document.write(
			`<!DOCTYPE html>
			<html>
			<head>
				<meta charset="utf-8">
				<title>${frappe.utils.escape_html(__("Supplier Quotation Comparison"))}</title>
			</head>
			<body>${html_content}</body>
			</html>`
		);
		print_window.document.close();
		print_window.focus();
		setTimeout(() => {
			print_window.print();
		}, 250);
	}
})();
