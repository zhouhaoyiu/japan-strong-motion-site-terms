#!/usr/bin/env python3
"""Validate the public event-adjusted manuscript release with the standard library."""

from __future__ import annotations

import csv
import math
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTICLE = ROOT / "outputs" / "cee_submission_latex_v0_8_english_article"
SUPPLEMENT = ARTICLE / "supplement"
CHINESE = ROOT / "outputs" / "cee_submission_latex_v0_8_chinese_review_article"
ADVISOR = ROOT / "outputs" / "advisor_chinese_manuscript_v1"
PERIODS = {0.1, 0.2, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def read_csv(name: str) -> list[dict[str, str]]:
    path = SUPPLEMENT / name
    require(path.is_file(), f"missing {path.relative_to(ROOT)}")
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def float_periods(rows: list[dict[str, str]]) -> set[float]:
    return {float(row["period_s"]) for row in rows}


def validate_files() -> None:
    required = [
        ARTICLE / "main.tex",
        ARTICLE / "main.pdf",
        ARTICLE / "supplementary_information.tex",
        ARTICLE / "supplementary_information.pdf",
        ARTICLE / "build_event_adjusted_supplement_figures.py",
        ROOT / "work" / "jshis_event_adjusted_station_model.py",
        ROOT / "work" / "audit_jshis_flatfile_selection.py",
        ROOT / "work" / "jshis_independent_gmpe_replication.py",
        ROOT / "work" / "jshis_station_uncertainty_propagation.py",
        ROOT / "work" / "jshis_spatial_model_complexity_audit.py",
        ROOT / "work" / "jshis_mf2013_applicability_audit.py",
        ROOT / "work" / "jshis_kiknet_surface_borehole_validation.py",
        ROOT / "work" / "jshis_cross_network_transfer_validation.py",
        ROOT / "work" / "jshis_temporal_network_transfer_validation.py",
        ROOT / "work" / "esm_external_station_validation.py",
        ROOT / "work" / "jshis_source_category_response_sensitivity.py",
        ROOT / "work" / "jshis_source_conditioned_station_fields.py",
        ROOT / "work" / "sung2025_kanto_external_comparison.py",
        ROOT / "work" / "jshis_hazard_impact_robustness.py",
        ROOT / "work" / "jshis_robustness_stress_tests.py",
        ROOT / "work" / "jshis_path_stratification_audit.py",
        ROOT / "work" / "jshis_balanced_station_model.py",
        ROOT / "work" / "verify_public_inputs.py",
        ROOT / "work" / "build_cee_initial_submission_package.py",
        ROOT / "work" / "validate_compact_peer_review_archive.py",
        ROOT / "environment.yml",
        ROOT / "public_inputs_manifest.tsv",
        ARTICLE / "figures" / "figure_ground_motion_model_sensitivity.pdf",
        ARTICLE / "figures" / "supplementary_figure_station_uncertainty.pdf",
        ARTICLE / "figures" / "supplementary_figure_robustness_stress_tests.pdf",
        ARTICLE / "figures" / "figure_path_stratification.pdf",
        ARTICLE / "figures" / "figure_kiknet_surface_borehole_validation.pdf",
        ARTICLE / "figures" / "figure_kiknet_spectral_shape_validation.pdf",
        ARTICLE / "figures" / "figure_cross_network_transfer_validation.pdf",
        ARTICLE / "figures" / "figure_esm_external_validation.pdf",
        ARTICLE / "figures" / "supplementary_figure_source_category_response.pdf",
        ARTICLE / "figures" / "supplementary_figure_source_conditioned_fields.pdf",
        ARTICLE / "figures" / "supplementary_figure_sung2025_kanto_external.pdf",
        ARTICLE / "figures" / "supplementary_figure_temporal_network_transfer.pdf",
        ARTICLE / "figures" / "supplementary_figure_hazard_impact_robustness.pdf",
        ARTICLE / "figures" / "supplementary_figure_balanced_station_model.pdf",
        SUPPLEMENT / "jshis_flatfile_selection_audit.csv",
        SUPPLEMENT / "jshis_flatfile_selection_audit.md",
        SUPPLEMENT / "jshis_spatial_model_complexity_sensitivity.csv",
        SUPPLEMENT / "jshis_spatial_model_complexity_sensitivity.md",
        SUPPLEMENT / "jshis_mf2013_applicability_sensitivity.csv",
        SUPPLEMENT / "jshis_mf2013_applicability_sensitivity.md",
        SUPPLEMENT / "jshis_kiknet_surface_borehole_station_transfer.csv",
        SUPPLEMENT / "jshis_kiknet_surface_borehole_validation.csv",
        SUPPLEMENT / "jshis_kiknet_surface_borehole_validation.md",
        SUPPLEMENT / "jshis_kiknet_spectral_shape_rows.csv",
        SUPPLEMENT / "jshis_kiknet_spectral_shape_validation.csv",
        SUPPLEMENT / "jshis_cross_network_transfer_metrics.csv",
        SUPPLEMENT / "jshis_cross_network_transfer_predictions.csv",
        SUPPLEMENT / "jshis_cross_network_transfer_validation.md",
        SUPPLEMENT / "jshis_temporal_network_transfer_metrics.csv",
        SUPPLEMENT / "jshis_temporal_network_transfer_predictions.csv",
        SUPPLEMENT / "jshis_temporal_network_event_splits.csv",
        SUPPLEMENT / "jshis_temporal_network_transfer_validation.md",
        SUPPLEMENT / "jshis_hazard_impact_interval_robustness.csv",
        SUPPLEMENT / "jshis_hazard_impact_independent_model_stations.csv",
        SUPPLEMENT / "jshis_hazard_impact_independent_model_summary.csv",
        SUPPLEMENT / "jshis_hazard_impact_robustness.md",
        SUPPLEMENT / "esm_external_selection_audit.csv",
        SUPPLEMENT / "esm_external_decomposition_metrics.csv",
        SUPPLEMENT / "esm_external_station_terms.csv",
        SUPPLEMENT / "esm_external_repeatability_metrics.csv",
        SUPPLEMENT / "esm_external_repeatability_pairs.csv",
        SUPPLEMENT / "esm_japan_station_field_comparison.csv",
        SUPPLEMENT / "esm_cross_region_transfer_metrics.csv",
        SUPPLEMENT / "esm_cross_region_transfer_predictions.csv",
        SUPPLEMENT / "esm_local_spatial_prediction_metrics.csv",
        SUPPLEMENT / "esm_local_spatial_prediction_predictions.csv",
        SUPPLEMENT / "esm_external_validation.md",
        SUPPLEMENT / "jshis_source_category_surface_spectrum_values.csv",
        SUPPLEMENT / "jshis_source_category_surface_spectrum_summary.csv",
        SUPPLEMENT / "jshis_source_category_sa3_station_comparison.csv",
        SUPPLEMENT / "jshis_source_category_response_sensitivity.md",
        SUPPLEMENT / "jshis_source_conditioned_station_terms.csv",
        SUPPLEMENT / "jshis_source_conditioned_station_predictions.csv",
        SUPPLEMENT / "jshis_source_conditioned_station_metrics.csv",
        SUPPLEMENT / "jshis_source_conditioned_station_bootstrap.csv",
        SUPPLEMENT / "jshis_source_conditioned_hazard_values.csv",
        SUPPLEMENT / "jshis_source_conditioned_hazard_summary.csv",
        SUPPLEMENT / "jshis_source_conditioned_station_fields.md",
        SUPPLEMENT / "sung2025_kanto_sa5_matched_station_fields.csv",
        SUPPLEMENT / "sung2025_kanto_sa5_external_metrics.csv",
        SUPPLEMENT / "sung2025_kanto_sa5_spatial_block_bootstrap.csv",
        SUPPLEMENT / "sung2025_kanto_sa5_input_metadata.csv",
        SUPPLEMENT / "sung2025_kanto_sa5_external_comparison.md",
    ]
    for path in required:
        require(path.is_file() and path.stat().st_size > 0, f"missing or empty {path.relative_to(ROOT)}")

    with (ROOT / "public_inputs_manifest.tsv").open(newline="", encoding="utf-8") as handle:
        inputs = list(csv.DictReader(handle, delimiter="\t"))
    require(
        {row["role"] for row in inputs}
        == {
            "strong_motion_flatfile",
            "mf2013_coefficients",
            "jshis_response_spectra",
            "jshis_response_spectra_active_shallow",
            "jshis_response_spectra_subduction",
            "sung2025_kanto_site_field",
        },
        "public input manifest roles are incomplete",
    )
    require(all(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) for row in inputs), "invalid input SHA-256")
    require(all(row["source_url"].startswith("https://") for row in inputs), "input source URL is not HTTPS")


def validate_manuscript() -> None:
    text = (ARTICLE / "main.tex").read_text(encoding="utf-8")
    title_match = re.search(r"\\LARGE\\bfseries (.*?)\\par", text)
    require(title_match is not None, "title not found")
    title = title_match.group(1)
    title_words = re.findall(r"[A-Za-z0-9]+", title)
    require(len(title_words) <= 15, f"title has {len(title_words)} words")
    require(not re.search(r"[,.:;!?]", title), "title contains punctuation")

    abstract_source = text.split(r"\noindent\textbf{Abstract}", 1)[1].split(r"\section{Introduction}", 1)[0]
    transition = re.search(r"Here we analyse", abstract_source)
    require(transition is not None, "abstract lacks a direct method transition")
    background = abstract_source[: transition.start()]
    require(background.count(".") == 3, "abstract does not define the station term and its stability test")
    abstract = re.sub(r"\\[A-Za-z]+(?:\{[^}]*\})?", " ", abstract_source)
    abstract_words = re.findall(r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*", abstract)
    require(len(abstract_words) <= 150, f"abstract has {len(abstract_words)} words")
    require("222,664" in abstract and "surface records" in abstract, "abstract lacks the surface-record sample")
    require("We define a station term as" in abstract, "abstract does not define the station term")
    require("A term is stable when" in abstract, "abstract does not define station-term stability")
    for claim in [
        "0.890",
        "19.4",
        "0.635",
        "0.304",
        "0.624",
        "1.338",
        "European-Mediterranean",
    ]:
        require(claim in abstract, f"abstract lacks key result: {claim}")
    require(
        "5th--95th percentile interval of 0.624--1.338" in abstract_source,
        "abstract misstates the station-adjustment percentile interval",
    )
    require("Station-level uncertainty remains large" in abstract, "abstract omits station-level uncertainty")
    require("Supplementary Methods" in text, "main manuscript does not cite Supplementary Methods")
    require("probabilistic response spectra" not in title, "title overstates the fixed-probability analysis")
    require(
        "its correlation with the primary terms is 0.989 across the 1,628 analysis stations" in text,
        "anomalous-intensity comparison does not match the figure analysis sample",
    )
    require("correlate at 0.971" not in text, "all-station anomalous-intensity result remains in the analysis-sample text")
    for claim in ["10.5\\%", "14.0\\%", "7.1\\%", "19.3\\%"]:
        require(claim in text, f"manuscript lacks model-complexity result: {claim}")

    subheadings = re.findall(r"\\subsection\{([^}]*)\}", text)
    require(all(len(heading) < 60 for heading in subheadings), "a Results or Methods subheading has 60 or more characters")
    require(
        all(not re.search(r"[,.:;!?]", heading) for heading in subheadings),
        "a Results or Methods subheading contains punctuation",
    )
    main_text = text.split(r"\section{Introduction}", 1)[1].split(r"\section{Methods}", 1)[0]
    main_text = re.sub(r"\\begin\{(?:figure|table)\}.*?\\end\{(?:figure|table)\}", " ", main_text, flags=re.S)
    main_text = re.sub(r"\\[A-Za-z]+(?:\[[^]]*\])?(?:\{[^}]*\})?", " ", main_text)
    main_words = re.findall(r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*", main_text)
    require(len(main_words) <= 5_000, f"Introduction, Results and Discussion have {len(main_words)} words")
    display_items = len(re.findall(r"\\begin\{(?:figure|table)\}", text.split(r"\section{Methods}", 1)[0]))
    require(display_items <= 10, f"main manuscript has {display_items} display items")
    introduction = text.split(r"\section{Introduction}", 1)[1].split(r"\section{Results}", 1)[0]
    introduction_words = re.findall(r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*", introduction)
    require(len(introduction_words) < 1_000, f"Introduction has {len(introduction_words)} words")
    last_introduction_paragraph = [paragraph for paragraph in introduction.split("\n\n") if paragraph.strip()][-1]
    for phrase in [
        "recording networks",
        "surface-to-borehole response-spectrum ratios",
        "source-class and regional tests",
    ]:
        require(phrase in last_introduction_paragraph, f"Introduction scope paragraph lacks: {phrase}")
    require(
        "The manuscript and code were written by the authors. ChatGPT was used only for language and formatting revision and code verification" in text,
        "generative-AI assistance statement is not in the approved wording",
    )
    require(
        "Haoyu Zhou designed the analysis" in text and "Qiang Ma supervised the study" in text,
        "author contributions do not use full author names",
    )
    require("H.Z. designed" not in text and "Q.M. supervised" not in text, "initial-only author contributions remain")
    require("No generative-AI image is included" in text, "generative-image status is not disclosed")
    require(
        text.count("accompanying peer-review archive") >= 2,
        "data or code availability does not provide the peer-review archive",
    )
    require(
        "archived with a DOI before publication" in text,
        "code availability lacks the planned public DOI release",
    )
    require(
        "Analysis and figure-generation code is available at" not in text,
        "private GitHub repository is incorrectly described as currently public",
    )
    require(r"M_{\mathrm{JMA}}\geq5" in text, "JMA magnitude threshold is not stated")
    require("8,675 lack finite F-net $M_w$" in text, "finite-Mw sample loss is not stated")
    require(r"moment magnitude $M_w\geq5$" not in text, "public subset is incorrectly labelled as Mw>=5")
    require(
        "Each fold fits the two-way event--station decomposition separately" in text,
        "independent earthquake-group test is not documented as separate two-way decompositions",
    )
    require("used only for manuscript-format checks" not in text, "obsolete AI-use statement remains")
    require(r"\section*{References}" not in text, "manual References heading duplicates the bibliography heading")
    for stale in ["322,020", "2,267", "23.1\\%", "0.589", "1.449", "0.048 g", "10,467", "13,437", "635 shallow", "0.926"]:
        require(stale not in text, f"stale claim remains: {stale}")

    cover = (ARTICLE / "cover_letter_cee.md").read_text(encoding="utf-8")
    cover_words = re.findall(r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*", cover)
    require(len(cover_words) <= 450, f"cover letter has {len(cover_words)} words")
    require(cover.startswith("17 August 2026"), "cover-letter date is not current")
    for claim in [
        "Stability of Japanese strong-motion station residuals and their effects on long-period response spectra",
        "Institute of Engineering Mechanics, China Earthquake Administration",
        "No. 29 Xuefu Road",
        "Harbin 150080",
        "maqiang@iem.ac.cn",
        "peer-review archive",
        "222,664",
        "0.890",
        "19.4%",
        "0.635",
        "13,430",
        "0.624--1.338",
        "not under consideration elsewhere",
        "approved by both authors",
    ]:
        require(claim in cover, f"cover letter lacks: {claim}")


def validate_supplementary_order() -> None:
    main_text = (ARTICLE / "main.tex").read_text(encoding="utf-8")
    supplement_text = (ARTICLE / "supplementary_information.tex").read_text(encoding="utf-8")
    main_title = re.search(r"\\LARGE\\bfseries (.*?)\\par", main_text)
    require(main_title is not None and main_title.group(1) in supplement_text, "supplement title differs from main title")
    for kind, expected in [("Fig", 14)]:
        seen: list[int] = []
        for value in re.findall(rf"Supplementary {kind}\.?\s*(\d+)", main_text):
            number = int(value)
            if number not in seen:
                seen.append(number)
        require(seen == list(range(1, expected + 1)), f"Supplementary {kind} first-appearance order is {seen}")

    table_numbers = {
        int(value) for value in re.findall(r"Supplementary Table\.?\s*(\d+)", main_text)
    }
    require(
        table_numbers == set(range(1, 27)),
        f"Supplementary Table citations are {sorted(table_numbers)}",
    )

    require(
        len(re.findall(r"\\begin\{table\}", supplement_text)) == 26,
        "Supplementary Information does not contain twenty-six tables",
    )
    require(
        r"\renewcommand{\figurename}{Supplementary Figure}" in supplement_text
        and r"\renewcommand{\tablename}{Supplementary Table}" in supplement_text,
        "Supplementary figure or table naming is not configured",
    )
    require(r"\caption{Supplementary Table" not in supplement_text, "a supplementary table caption repeats its number")
    require(
        len(re.findall(r"\\begin\{figure\}", supplement_text)) == 14,
        "Supplementary Information does not contain fourteen figures",
    )
    require(
        r"\renewcommand{\refname}{Supplementary References}" in supplement_text
        and r"\section*{Supplementary References}" not in supplement_text,
        "Supplementary References heading is duplicated or mislabelled",
    )


def citation_order(text: str) -> tuple[list[str], list[str]]:
    body = text.split(r"\begin{thebibliography}", 1)[0]
    first_appearance: list[str] = []
    for group in re.findall(r"\\cite\{([^}]*)\}", body):
        for key in group.split(","):
            if key not in first_appearance:
                first_appearance.append(key)
    bibliography = re.findall(r"\\bibitem\{([^}]*)\}", text)
    return first_appearance, bibliography


def bibliography_entries(text: str) -> dict[str, str]:
    matches = list(re.finditer(r"\\bibitem\{([^}]*)\}", text))
    entries: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else text.find(r"\end{thebibliography}", match.end())
        entries[match.group(1)] = " ".join(text[match.end() : end].split())
    return entries


def validate_references() -> None:
    main_text = (ARTICLE / "main.tex").read_text(encoding="utf-8")
    supplement_text = (ARTICLE / "supplementary_information.tex").read_text(encoding="utf-8")
    for name, text, expected in [
        ("main manuscript", main_text, 37),
        ("Supplementary Information", supplement_text, 16),
    ]:
        cited, bibliography = citation_order(text)
        require(len(bibliography) == expected, f"unexpected {name} reference count: {len(bibliography)}")
        require(cited == bibliography, f"{name} references are missing, uncited or out of first-appearance order")

    shared = (ARTICLE / "references_shared.tex").read_text(encoding="utf-8")
    shared_keys = re.findall(r"\\bibitem\{([^}]*)\}", shared)
    main_keys = re.findall(r"\\bibitem\{([^}]*)\}", main_text)
    require(shared_keys == main_keys, "Chinese shared-reference keys differ from the English manuscript")
    require(
        bibliography_entries(shared) == bibliography_entries(main_text),
        "Chinese shared-reference content differs from the English manuscript",
    )
    reference_documents = [
        ("main manuscript", main_text),
        ("Chinese shared references", shared),
        ("Supplementary Information", supplement_text),
    ]
    chinese_reference_path = CHINESE / "references_chinese.tex"
    if chinese_reference_path.is_file():
        chinese_references = chinese_reference_path.read_text(encoding="utf-8")
        require(
            set(re.findall(r"\\bibitem\{([^}]*)\}", chinese_references)) == set(main_keys),
            "Chinese manuscript reference keys differ from the English manuscript",
        )
        require(
            bibliography_entries(chinese_references) == bibliography_entries(main_text),
            "Chinese manuscript reference content differs from the English manuscript",
        )
        reference_documents.insert(2, ("Chinese manuscript references", chinese_references))
    main_entries = bibliography_entries(main_text)
    require(
        all("https://" in entry for entry in main_entries.values()),
        "a main reference lacks a DOI or official HTTPS source",
    )
    supplement_entries = bibliography_entries(supplement_text)
    require(
        all("https://" in entry for entry in supplement_entries.values()),
        "a supplementary reference lacks a DOI or official HTTPS source",
    )
    for name, text in reference_documents:
        require("Dohi, Y. et al." in text, f"{name} does not abbreviate the six-author Dohi reference")
        require("Dohi, Y., Shigeno" not in text, f"{name} retains all six Dohi authors")


def validate_chinese_sync() -> None:
    if not (CHINESE / "main_zh.tex").is_file():
        return
    for path in [
        CHINESE / "main_zh.tex",
        CHINESE / "main_zh.pdf",
        CHINESE / "main_zh_preview_safe.pdf",
        CHINESE / "references_chinese.tex",
        ADVISOR / "main_zh.tex",
        ADVISOR / "main_zh.pdf",
        ADVISOR / "main_zh_preview_safe.pdf",
    ]:
        require(path.is_file() and path.stat().st_size > 0, f"missing or empty local Chinese artifact: {path}")
    main_text = (ARTICLE / "main.tex").read_text(encoding="utf-8")
    chinese_text = (CHINESE / "main_zh.tex").read_text(encoding="utf-8")
    main_title = re.search(r"\\LARGE\\bfseries (.*?)\\par", main_text)
    require(main_title is not None and main_title.group(1) in chinese_text, "English title in Chinese manuscript is not synchronized")
    require(
        "台站间残差的稳定性" in chinese_text and "固定超越概率" in chinese_text,
        "Chinese title does not reflect the station-term or fixed-probability scope",
    )
    require("单台站修正仍有较大不确定性" in chinese_text, "Chinese manuscript omits station-level uncertainty")
    english_abstract = main_text.split(r"\noindent\textbf{Abstract}", 1)[1].split(
        r"\section{Introduction}", 1
    )[0]
    chinese_english_abstract = chinese_text.split(r"\noindent{\bfseries Abstract:}", 1)[1].split(
        r"\noindent{\bfseries Keywords:", 1
    )[0]
    require(
        " ".join(english_abstract.split()) == " ".join(chinese_english_abstract.split()),
        "English abstract in the Chinese manuscript is not synchronized",
    )

    chinese_citations: list[str] = []
    for group in re.findall(r"\\cite\{([^}]*)\}", chinese_text):
        for key in group.split(","):
            if key not in chinese_citations:
                chinese_citations.append(key)
    chinese_reference_text = (CHINESE / "references_chinese.tex").read_text(encoding="utf-8")
    chinese_bibliography = re.findall(r"\\bibitem\{([^}]*)\}", chinese_reference_text)
    require(
        chinese_citations == chinese_bibliography,
        "Chinese references are missing, uncited or out of first-appearance order",
    )

    for stale in [
        "0.780",
        "0.625",
        "1.366",
        "0.074 g",
        "1,153",
        "9.9\\%",
        "53,517",
        "488个地震",
        "未复原Kanno-PGA距离截断",
    ]:
        require(stale not in chinese_text, f"stale Chinese claim remains: {stale}")
    for current in [
        "RotD100",
        "0.890",
        "0.770",
        "102,428",
        "0.988",
        "0.315",
        "0.290",
        "0.598",
        "20.8\\%",
        "0.536",
        "19.4\\%",
        "1,277",
        "547个检验台站",
        "0.635",
        "0.736",
        "79.7\\%",
        "57.9\\%",
        "12.6\\%",
        "0.624",
        "1.338",
        "0.075 g",
        "0.959",
        "4.1\\%",
        "35,857",
        "411个地震",
        "578个台站",
        "0.1 s的RMSE增加2.3\\%",
        "13,430",
        "634个欧洲--地中海",
        "0.929",
        "0.939",
        "0.928",
        "0.047",
        "0.074",
        "3.6\\%",
        "1,428个",
        "0.071 g",
    ]:
        require(current in chinese_text, f"Chinese manuscript lacks current result: {current}")
    require(
        "每轮用其中4组地震估计完整的地震--台站双因素模型，以余下1组地震独立检验"
        in chinese_text,
        "Chinese event-group method is stale",
    )
    section_markers = [
        r"\section{资料与研究方法}",
        r"\section{结果}",
        r"\section{讨论}",
        r"\section{结论}",
    ]
    require(
        [chinese_text.index(marker) for marker in section_markers]
        == sorted(chinese_text.index(marker) for marker in section_markers),
        "Chinese manuscript section order is stale",
    )
    for definition in [
        r"AVS30=\frac{30}",
        "$V_S=1.4$ km/s层顶界面埋深D1400",
        "Dbase为地震基岩面埋深",
        "深部沉积层修正项$G_d$和浅层场地修正项$G_s$",
        "场地（台站）间残差",
        "场地（台站）内残差",
        "地表/井下反应谱谱比",
        "空间分块交叉检验",
    ]:
        require(definition in chinese_text, f"Chinese site-parameter definition is missing: {definition}")
    for stale_term in [
        "冻结模型",
        "目标台站",
        "场地--空间模型",
        "台站倍率",
        "训练事件",
        "留出事件",
        "零台站项",
        "场地--位置回归",
        "台站残差场",
        "台站残差项",
        "剩余记录残差",
        "井地谱比",
        "扩展参数方案",
        "空间分区检验",
        "实测台站项",
        "官方谱坐标",
    ]:
        require(stale_term not in chinese_text, f"computer-centric Chinese term remains: {stale_term}")
    require(
        "令所有$\\delta S_i=0$，所得结果作为不进行台站修正的基准" in chinese_text,
        "Chinese no-station-adjustment baseline is not defined plainly",
    )
    require(
        r"figure_path_stratification.pdf" in chinese_text,
        "Chinese manuscript lacks the path-stratification figure",
    )
    require("补充表4" in chinese_text, "Chinese paired-sensor table is not cited")
    require("补充表12" in chinese_text and "补充图7" in chinese_text, "Chinese supplementary numbering is incomplete")
    require("补充表13" in chinese_text and "补充表14" in chinese_text, "Chinese sample-flow or component table is not cited")
    require("补充表15" in chinese_text, "Chinese complexity-sensitivity table is not cited")
    require("补充表16" in chinese_text, "Chinese MF2013-applicability table is not cited")
    require(
        all(f"补充表{number}" in chinese_text for number in [17, 18, 19, 20, 21, 22, 23]),
        "Chinese new validation tables are not cited",
    )
    require(
        all(f"补充图{number}" in chinese_text for number in range(1, 13)),
        "Chinese Supplementary Figure citations are incomplete",
    )
    require("复原样本筛选条件" in chinese_text, "Chinese MF2013 applicability boundary is missing")
    require("整体中位数取决于记录范围和台站集合" in chinese_text, "Chinese aggregate-median boundary is missing")
    require(r"M_{\mathrm{JMA}}\geq5" in chinese_text, "Chinese manuscript lacks the JMA magnitude threshold")
    require("8,675条缺少有效的F-net $M_w$" in chinese_text, "Chinese manuscript lacks the finite-Mw sample loss")
    require(chinese_text.count("随审稿档案提供") >= 2, "Chinese data or code availability is not synchronized")
    for claim in ["10.5\\%--14.0\\%", "7.1\\%--19.3\\%"]:
        require(claim in chinese_text, f"Chinese manuscript lacks model-complexity result: {claim}")


def validate_sample_selection() -> None:
    rows = read_csv("jshis_flatfile_selection_audit.csv")
    expected = [
        (1, "Public sub1-v2024 archive", 333_808, 0, 1_840, 2_581),
        (2, "Ground-surface installation", 231_380, 102_428, 1_840, 1_882),
        (3, "Finite F-net moment magnitude Mw", 222_705, 8_675, 1_737, 1_881),
        (4, "Supported source class and positive distance", 222_705, 0, 1_737, 1_881),
        (5, "Positive AVS30", 222_664, 41, 1_737, 1_880),
        (6, "Finite RotD100 and MF2013 predictions at all eight periods", 222_664, 0, 1_737, 1_880),
    ]
    observed = [
        (
            int(row["stage_order"]),
            row["stage"],
            int(row["records"]),
            int(row["excluded_at_stage"]),
            int(row["earthquakes"]),
            int(row["stations"]),
        )
        for row in rows
    ]
    require(observed == expected, f"flatfile sample flow differs from the audited release: {observed}")

    report = (SUPPLEMENT / "jshis_flatfile_selection_audit.md").read_text(encoding="utf-8")
    for claim in [
        "JMA magnitude range: 5.0--9.0",
        "Shortest-fault-distance range: 1.0001--299.9953 km",
        "Surface records with nonpositive AVS30: 42",
        "also lack finite Mw: 1",
        "3 s: 222,664",
    ]:
        require(claim in report, f"flatfile selection report lacks: {claim}")


def validate_esm_external() -> None:
    selection = read_csv("esm_external_selection_audit.csv")
    require(len(selection) == 12, "ESM selection audit coverage changed")
    final = {
        row["analysis"]: (int(row["n_records"]), int(row["n_events"]), int(row["n_stations"]))
        for row in selection
        if row["stage"] == "iterative_event_station_support"
    }
    require(
        final
        == {
            "bindi2014_rhyp_mw4.5-7.6_2015-01-01": (13_430, 634, 539),
            "bindi2014_rhyp_mw5-7.6_2015-01-01": (5_411, 213, 371),
            "kotha2020_rjb_mw4.5-7.4_all": (1_616, 72, 193),
        },
        f"ESM supported samples changed: {final}",
    )

    decomposition = read_csv("esm_external_decomposition_metrics.csv")
    require(len(decomposition) == 9, "ESM decomposition coverage changed")
    require(
        max(float(row["solver_max_relative_normal_residual"]) for row in decomposition) < 3e-10,
        "an ESM component solver residual is too large",
    )

    metrics = read_csv("esm_external_repeatability_metrics.csv")
    require(len(metrics) == 54, "ESM repeatability metric coverage changed")
    means = [row for row in metrics if row["scope"] == "fold_mean"]
    require(len(means) == 9, "ESM fold-mean coverage changed")
    primary = {
        float(row["period_s"]): row
        for row in means
        if row["backbone"] == "bindi2014_rhyp"
        and float(row["minimum_mw"]) == 4.5
        and row["start_date"] == "2015-01-01"
    }
    expected = {
        1.0: (0.9285, 0.9288, 66.7, 66.9),
        2.0: (0.9391, 0.9394, 69.4, 69.6),
        3.0: (0.9277, 0.9280, 66.3, 66.5),
    }
    require(set(primary) == {1.0, 2.0, 3.0}, "ESM primary periods changed")
    for period, (r_low, r_high, gain_low, gain_high) in expected.items():
        row = primary[period]
        require(r_low < float(row["pearson"]) < r_high, f"ESM SA{period:g} correlation changed")
        require(gain_low < float(row["rmse_gain_pct"]) < gain_high, f"ESM SA{period:g} gain changed")
        require(float(row["pearson_ci_low"]) > 0.89, f"ESM SA{period:g} correlation interval degraded")
        require(float(row["rmse_gain_pct_ci_low"]) > 60, f"ESM SA{period:g} gain interval degraded")

    magnitude_sensitivity = [
        row
        for row in means
        if row["backbone"] == "bindi2014_rhyp" and float(row["minimum_mw"]) == 5.0
    ]
    require(
        len(magnitude_sensitivity) == 3
        and min(float(row["pearson_ci_low"]) for row in magnitude_sensitivity) > 0.81
        and min(float(row["rmse_gain_pct_ci_low"]) for row in magnitude_sensitivity) > 43,
        "ESM Mw>=5 sensitivity is incomplete or degraded",
    )
    kotha3 = next(
        row
        for row in means
        if row["backbone"] == "kotha2020_rjb" and float(row["period_s"]) == 3.0
    )
    require(float(kotha3["rmse_gain_pct_ci_low"]) < 0, "Kotha SA3 sample-limited interval no longer crosses zero")

    field = read_csv("esm_japan_station_field_comparison.csv")
    require(len(field) == 6, "ESM-Japan field comparison coverage changed")
    esm3 = next(row for row in field if row["region"] == "ESM Europe" and float(row["period_s"]) == 3.0)
    japan3 = next(row for row in field if row["region"] == "J-SHIS Japan" and float(row["period_s"]) == 3.0)
    require(0.242 < float(esm3["weighted_std_log10"]) < 0.244, "ESM SA3 field amplitude changed")
    require(0.167 < float(japan3["weighted_std_log10"]) < 0.169, "Japan SA3 comparison amplitude changed")

    transfer = read_csv("esm_cross_region_transfer_metrics.csv")
    require(len(transfer) == 3 and float_periods(transfer) == {1.0, 2.0, 3.0}, "ESM transfer coverage changed")
    require(
        {row["prediction_centering"] for row in transfer}
        == {"target_prediction_weighted_zero_without_labels"},
        "ESM transfer centring rule changed",
    )
    transfer3 = next(row for row in transfer if float(row["period_s"]) == 3.0)
    require(0.046 < float(transfer3["pearson"]) < 0.049, "Japan-to-ESM SA3 correlation changed")
    require(-2.9 < float(transfer3["rmse_gain_pct"]) < -2.6, "Japan-to-ESM SA3 gain changed")
    require(
        all(float(row["rmse_gain_pct"]) < 0 for row in transfer),
        "the adverse Japan-to-ESM point transfer result disappeared",
    )

    spatial = read_csv("esm_local_spatial_prediction_metrics.csv")
    require(
        {row["scope"] for row in spatial}
        == {"spatial_fold", "overall", "event_fold", "event_fold_mean"},
        "ESM local spatial validation scopes changed",
    )
    require(
        {int(float(row["n_spatial_blocks"])) for row in spatial} == {3},
        "ESM objective spatial-block count changed",
    )
    full3 = next(
        row for row in spatial
        if row["scope"] == "overall"
        and row["model"] == "common_site_hgb"
        and float(row["period_s"]) == 3.0
    )
    strict3 = next(
        row for row in spatial
        if row["scope"] == "event_fold_mean"
        and row["model"] == "common_site_hgb"
        and float(row["period_s"]) == 3.0
    )
    require(0.073 < float(full3["pearson"]) < 0.075, "ESM local SA3 correlation changed")
    require(-3.8 < float(full3["rmse_gain_pct"]) < -3.5, "ESM local SA3 gain changed")
    require(0.020 < float(strict3["pearson"]) < 0.022, "ESM strict SA3 correlation changed")
    require(-3.9 < float(strict3["rmse_gain_pct"]) < -3.5, "ESM strict SA3 gain changed")
    require(
        all(
            float(row["rmse_gain_pct"]) < 0
            for row in spatial
            if row["scope"] in {"overall", "event_fold_mean"}
        ),
        "an ESM aggregate spatial result changed sign",
    )

    audit = (SUPPLEMENT / "esm_external_validation.md").read_text(encoding="utf-8")
    for claim in [
        "084ef4c7519fdeb26a05db9ad980535cd4c2207b2358d6b668cd5dafb4f0c724",
        "4.5 <= Mw <= 7.6",
        "0.928",
        "RMSE gain 66.4%",
        "correlation 0.047 and RMSE gain -2.8%",
        "fixed minimum of 30 stations per block selected 3 blocks",
        "correlation 0.021",
        "RMSE gain -3.7%",
    ]:
        require(claim in audit, f"ESM audit lacks: {claim}")


def validate_source_category_response() -> None:
    summary = read_csv("jshis_source_category_surface_spectrum_summary.csv")
    require(len(summary) == 96, f"unexpected source-category summary rows: {len(summary)}")
    require(
        {row["source_category"] for row in summary}
        == {"all_earthquakes", "active_shallow", "subduction"},
        "source-category response coverage changed",
    )
    selected = {
        row["source_category"]: row
        for row in summary
        if float(row["period_s"]) == 3.0 and row["probability_level"] == "50y_10pct"
    }
    require(set(selected) == {"all_earthquakes", "active_shallow", "subduction"}, "SA3 source summaries missing")
    require(
        0.030 < float(selected["active_shallow"]["official_vs400_sa_g_q50"]) < 0.032,
        "active-shallow SA3 median changed",
    )
    require(
        0.070 < float(selected["subduction"]["official_vs400_sa_g_q50"]) < 0.072,
        "subduction SA3 median changed",
    )
    stations = read_csv("jshis_source_category_sa3_station_comparison.csv")
    require(len(stations) == 1_628, f"unexpected source-category station rows: {len(stations)}")
    counts: defaultdict[str, int] = defaultdict(int)
    for row in stations:
        counts[row["dominant_source_category"]] += 1
    require(
        dict(counts) == {"subduction": 1_428, "active_shallow": 200},
        f"source-category dominance counts changed: {dict(counts)}",
    )
    audit = (SUPPLEMENT / "jshis_source_category_response_sensitivity.md").read_text(encoding="utf-8")
    for claim in [
        "ec1ab8436bffa628788a67b4cfeeded59b6debd9eb8979cdc82f95a0deeb1532",
        "75e9c127556a4b76da655c733f33cce0fbbb93a451f41d2b2513ffb6769d64f7",
        "They are not summed",
        "Paired stations: 1,628",
        "subduction ordinate is at least as large at 1,428 stations",
    ]:
        require(claim in audit, f"source-category audit lacks: {claim}")


def validate_source_conditioned_fields() -> None:
    metrics = read_csv("jshis_source_conditioned_station_metrics.csv")
    require(len(metrics) == 288, f"unexpected source-conditioned metric rows: {len(metrics)}")
    require(float_periods(metrics) == PERIODS, "source-conditioned period coverage changed")
    require(
        {row["source_type"] for row in metrics} == {"Crustal", "Interplate", "Intraplate"},
        "source-conditioned class coverage changed",
    )
    selected = [
        row
        for row in metrics
        if row["model"] == "physical_spatial_hgb" and row["scope"] == "overall"
    ]
    require(len(selected) == 24, "source-conditioned primary metric coverage changed")
    by_key = {(row["source_type"], float(row["period_s"])): row for row in selected}
    require(
        8.8 < float(by_key[("Crustal", 3.0)]["rmse_reduction_vs_zero_pct"]) < 9.0,
        "crustal SA3 gain changed",
    )
    require(
        14.2 < float(by_key[("Intraplate", 3.0)]["rmse_reduction_vs_zero_pct"]) < 14.4
        and 14.7 < float(by_key[("Intraplate", 5.0)]["rmse_reduction_vs_zero_pct"]) < 14.9,
        "intraplate long-period gains changed",
    )
    require(
        float(by_key[("Crustal", 0.1)]["rmse_reduction_vs_zero_pct"]) < 0
        and float(by_key[("Interplate", 2.0)]["rmse_reduction_vs_zero_pct"]) < 0,
        "an adverse source-conditioned result disappeared",
    )

    bootstrap = read_csv("jshis_source_conditioned_station_bootstrap.csv")
    require(len(bootstrap) == 48, "source-conditioned bootstrap coverage changed")
    intraplate5 = next(
        row
        for row in bootstrap
        if row["source_type"] == "Intraplate"
        and row["model"] == "physical_spatial_hgb"
        and float(row["period_s"]) == 5.0
    )
    require(float(intraplate5["rmse_gain_pct_ci_low"]) > 10.0, "intraplate SA5 interval degraded")

    hazard = read_csv("jshis_source_conditioned_hazard_summary.csv")
    require(len(hazard) == 96, f"unexpected source-conditioned hazard rows: {len(hazard)}")
    require(
        {row["hazard_scenario"] for row in hazard}
        == {"active_shallow_crustal", "subduction_interplate", "subduction_intraplate"},
        "source-conditioned hazard scenarios changed",
    )
    hazard3 = {
        row["hazard_scenario"]: row
        for row in hazard
        if float(row["period_s"]) == 3.0 and row["probability_level"] == "50y_10pct"
    }
    require(
        0.032 < float(hazard3["active_shallow_crustal"]["adjusted_surface_sa_g_q50"]) < 0.034,
        "source-conditioned active-shallow median changed",
    )
    require(
        0.083 < float(hazard3["subduction_interplate"]["adjusted_surface_sa_g_q50"]) < 0.085
        and 0.082 < float(hazard3["subduction_intraplate"]["adjusted_surface_sa_g_q50"]) < 0.084,
        "source-conditioned subduction medians changed",
    )
    audit = (SUPPLEMENT / "jshis_source_conditioned_station_fields.md").read_text(encoding="utf-8")
    for claim in [
        "Every class, period and spatial fold is retained",
        "RMSE gain -0.8%",
        "RMSE gain 14.8%",
        "they are not averaged because official source weights are unavailable",
        "do not replace source-specific terms inside a production PSHA integral",
    ]:
        require(claim in audit, f"source-conditioned audit lacks: {claim}")


def validate_sung2025_external_comparison() -> None:
    metrics = read_csv("sung2025_kanto_sa5_external_metrics.csv")
    require(len(metrics) == 6, f"unexpected Sung comparison rows: {len(metrics)}")
    require(
        {row["comparison_field"] for row in metrics}
        == {
            "crustal_observed",
            "crustal_oof_spatial",
            "crustal_oof_physical",
            "full_observed",
            "full_oof_spatial",
            "full_oof_physical",
        },
        "Sung comparison field coverage changed",
    )
    primary = next(row for row in metrics if row["comparison_field"] == "crustal_observed")
    require(int(primary["n_stations"]) == 364, "Sung source-matched station count changed")
    require(0.303 < float(primary["pearson"]) < 0.305, "Sung source-matched Pearson changed")
    require(0.371 < float(primary["spearman"]) < 0.373, "Sung source-matched Spearman changed")
    require(
        0.16 < float(primary["pearson_ci_low"]) < 0.17
        and 0.43 < float(primary["pearson_ci_high"]) < 0.44,
        "Sung source-matched spatial interval changed",
    )
    source_oof = next(row for row in metrics if row["comparison_field"] == "crustal_oof_spatial")
    full_oof = next(row for row in metrics if row["comparison_field"] == "full_oof_spatial")
    require(0.13 < float(source_oof["pearson"]) < 0.14, "Sung source-conditioned OOF result changed")
    require(0.34 < float(full_oof["pearson"]) < 0.36, "Sung all-source OOF result changed")

    matched = read_csv("sung2025_kanto_sa5_matched_station_fields.csv")
    require(len(matched) == 2_259, f"unexpected Sung matched rows: {len(matched)}")
    metadata = read_csv("sung2025_kanto_sa5_input_metadata.csv")
    require(len(metadata) == 1, "Sung input metadata row missing")
    meta = metadata[0]
    require(int(meta["total_grid_rows"]) == 250_000, "Sung total grid size changed")
    require(int(meta["valid_grid_rows"]) == 133_151, "Sung valid grid size changed")
    require(
        meta["input_sha256"] == "cb8917049b026b0f96dbf020c7f3dfdb1534c988b5dcbd6724d8e4b398c686b4",
        "Sung extracted CSV digest changed",
    )
    threshold = float(meta["match_threshold_km"])
    require(1.20 < threshold < 1.21, "Sung match threshold changed")
    require(
        max(float(row["grid_match_distance_km"]) for row in matched) <= threshold + 1e-9,
        "a Sung station match exceeds the locked threshold",
    )
    audit = (SUPPLEMENT / "sung2025_kanto_sa5_external_comparison.md").read_text(encoding="utf-8")
    for claim in [
        "No geographic response-value screen is applied",
        "Pearson correlation is 0.304",
        "Spearman correlation is 0.372",
        "does not equate the two amplitudes",
    ]:
        require(claim in audit, f"Sung external audit lacks: {claim}")


def validate_mf2013_applicability() -> None:
    rows = read_csv("jshis_mf2013_applicability_sensitivity.csv")
    require(len(rows) == 8 and float_periods(rows) == PERIODS, "MF2013 applicability period coverage mismatch")
    require(all(float(row["minimum_mw"]) == 5.5 for row in rows), "MF2013 sensitivity magnitude screen changed")
    require(
        all(float(row["maximum_distance_km_exclusive"]) == 200.0 for row in rows),
        "MF2013 sensitivity distance screen changed",
    )
    require(
        all(float(row["minimum_kanno_pga_cm_s2"]) == 10.0 for row in rows),
        "MF2013 sensitivity Kanno-PGA screen changed",
    )
    require(
        all(float(row["kanno_depth_boundary_km"]) == 30.0 for row in rows),
        "MF2013 sensitivity Kanno depth boundary changed",
    )
    require(
        all(int(float(row["minimum_event_stations"])) == 5 for row in rows),
        "MF2013 sensitivity event-station screen changed",
    )
    require(
        all(int(float(row["n_magnitude_distance_records"])) == 53_737 for row in rows),
        "MF2013 pre-Kanno record count changed",
    )
    require(
        all(int(float(row["n_kanno_pga_records"])) == 36_037 for row in rows),
        "MF2013 Kanno-screened record count changed",
    )
    require(all(int(float(row["n_records"])) == 35_857 for row in rows), "MF2013 sensitivity record count changed")
    require(all(int(float(row["n_events"])) == 411 for row in rows), "MF2013 sensitivity event count changed")
    require(
        all(int(float(row["n_eligible_stations"])) == 578 for row in rows),
        "MF2013 sensitivity eligible-station count changed",
    )
    require(
        max(float(row["solver_max_parameter_change"]) for row in rows) <= 1.01e-10,
        "MF2013 sensitivity decomposition did not converge",
    )

    sa3 = next(row for row in rows if float(row["period_s"]) == 3.0)
    bounds = {
        "station_field_correlation": (0.9593, 0.9595),
        "station_field_difference_q95_log10": (0.0821, 0.0823),
        "restricted_event_holdout_correlation": (0.7623, 0.7625),
        "restricted_spatial_rmse_gain_pct": (4.1, 4.2),
        "oof_prediction_correlation": (0.6482, 0.6485),
        "restricted_multiplier_q05": (0.659, 0.661),
        "restricted_multiplier_q50": (0.981, 0.983),
        "restricted_multiplier_q95": (1.502, 1.504),
        "common_surface_sa_median_g": (0.0943, 0.0946),
        "common_primary_adjusted_sa_median_g": (0.0982, 0.0985),
        "common_restricted_adjusted_sa_median_g": (0.0960, 0.0963),
    }
    for column, (low, high) in bounds.items():
        value = float(sa3[column])
        require(low < value < high, f"unexpected MF2013 applicability {column}: {value}")
    require(int(float(sa3["common_hazard_stations"])) == 578, "MF2013 common hazard-station count changed")

    short = next(row for row in rows if float(row["period_s"]) == 0.1)
    require(float(short["restricted_spatial_rmse_gain_pct"]) < 0, "adverse 0.1 s applicability result disappeared")
    require(
        all(float(row["restricted_spatial_rmse_gain_pct"]) > 0 for row in rows if float(row["period_s"]) >= 0.2),
        "a 0.2--5.0 s applicability spatial result is not positive",
    )


def validate_kiknet_paired_sensor() -> None:
    rows = read_csv("jshis_kiknet_surface_borehole_validation.csv")
    require(len(rows) == 56 and float_periods(rows) == PERIODS, "KiK-net paired-sensor coverage mismatch")
    require({row["scope"] for row in rows} == {"full", "fold", "fold_mean"}, "KiK-net validation scopes changed")
    require({int(float(row["event_split_seed"])) for row in rows} == {20_260_710}, "KiK-net event split seed changed")

    full = [row for row in rows if row["scope"] == "full"]
    require(len(full) == 8, "KiK-net full-period rows are incomplete")
    require(
        all(int(float(row["n_paired_records"])) == 102_428 for row in full),
        "KiK-net paired-record count changed",
    )
    require(
        all(int(float(row["n_paired_events"])) == 1_410 for row in full),
        "KiK-net paired-event count changed",
    )
    require(
        all(int(float(row["n_paired_stations"])) == 699 for row in full),
        "KiK-net paired-station count changed",
    )
    require(
        all(int(float(row["n_linked_station_terms"])) == 639 for row in full),
        "KiK-net linked station-term count changed",
    )
    full3 = next(row for row in full if float(row["period_s"]) == 3.0)
    require(0.314 < float(full3["station_transfer_pearson"]) < 0.316, "unexpected SA3 paired-sensor correlation")
    require(0.414 < float(full3["station_transfer_spearman"]) < 0.416, "unexpected SA3 paired-sensor rank correlation")
    require(
        0.326 < float(full3["station_transfer_depth_adjusted_pearson"]) < 0.328,
        "unexpected SA3 borehole-depth-adjusted correlation",
    )

    means = [row for row in rows if row["scope"] == "fold_mean"]
    require(len(means) == 8, "KiK-net fold means are incomplete")
    mean3 = next(row for row in means if float(row["period_s"]) == 3.0)
    require(0.987 < float(mean3["transfer_train_test_pearson"]) < 0.989, "unexpected SA3 transfer repeatability")
    require(0.289 < float(mean3["test_station_term_pearson"]) < 0.291, "unexpected SA3 held-event correlation")
    require(2.7 < float(mean3["transfer_prediction_rmse_gain_pct"]) < 2.8, "unexpected SA3 held-event gain")
    require(
        all(float(row["test_station_term_pearson"]) > 0 for row in means)
        and all(float(row["transfer_prediction_rmse_gain_pct"]) > 0 for row in means),
        "a KiK-net held-event result is nonpositive",
    )

    folds = [row for row in rows if row["scope"] == "fold"]
    require(len(folds) == 40, "KiK-net event folds are incomplete")
    require(
        max(float(row["train_solver_max_change"]) for row in folds) <= 1.01e-10
        and max(float(row["test_solver_max_change"]) for row in folds) <= 1.01e-10,
        "a KiK-net held-event decomposition did not converge",
    )

    stations = read_csv("jshis_kiknet_surface_borehole_station_transfer.csv")
    require(len(stations) == 5_592, f"unexpected KiK-net station-period rows: {len(stations)}")
    station_keys = {(row["surface_siteid2"], float(row["period_s"])) for row in stations}
    require(len(station_keys) == len(stations), "duplicate KiK-net station-period rows")


def validate_kiknet_spectral_shape() -> None:
    metrics = read_csv("jshis_kiknet_spectral_shape_validation.csv")
    require(len(metrics) == 7, f"unexpected spectral-shape metric rows: {len(metrics)}")
    require(
        {row["scope"] for row in metrics}
        == {"full", "held_event_fold", "held_event_fold_mean"},
        "spectral-shape validation scopes changed",
    )
    full = next(row for row in metrics if row["scope"] == "full")
    require(int(float(full["n_stations"])) == 639, "spectral-shape station count changed")
    require(0.676 < float(full["shape_pearson"]) < 0.678, "full spectral-shape correlation changed")
    require(
        0.648 < float(full["shape_pearson_ci_low"]) < 0.649
        and 0.703 < float(full["shape_pearson_ci_high"]) < 0.705,
        "full spectral-shape bootstrap interval changed",
    )
    require(
        0.768 < float(full["median_within_station_shape_correlation"]) < 0.770
        and 0.915 < float(full["positive_within_station_shape_fraction"]) < 0.916,
        "within-station spectral-shape result changed",
    )
    folds = [row for row in metrics if row["scope"] == "held_event_fold"]
    require(len(folds) == 5, "held-event spectral-shape folds are incomplete")
    require(
        min(float(row["shape_pearson"]) for row in folds) > 0.597
        and max(float(row["shape_pearson"]) for row in folds) < 0.671,
        "held-event spectral-shape range changed",
    )
    mean = next(row for row in metrics if row["scope"] == "held_event_fold_mean")
    require(0.635 < float(mean["shape_pearson"]) < 0.636, "mean held-event spectral shape changed")

    rows = read_csv("jshis_kiknet_spectral_shape_rows.csv")
    require(len(rows) == 28_472, f"unexpected station-period shape rows: {len(rows)}")
    keys = {(row["fold"], row["surface_siteid2"], row["period_s"]) for row in rows}
    require(len(keys) == len(rows), "duplicate station-period spectral-shape rows")


def validate_cross_network_transfer() -> None:
    metrics = read_csv("jshis_cross_network_transfer_metrics.csv")
    require(len(metrics) == 192, f"unexpected cross-network metric rows: {len(metrics)}")
    aggregate = [row for row in metrics if row["scope"] == "station_aggregate"]
    require(len(aggregate) == 32 and float_periods(aggregate) == PERIODS, "cross-network aggregate coverage changed")
    primary = [
        row
        for row in aggregate
        if row["source_network"] == "K-NET"
        and row["target_network"] == "KiK-net"
        and row["model"] == "physical_spatial_hgb"
    ]
    require(len(primary) == 8, "K-NET to KiK-net period coverage changed")
    require(
        min(float(row["pearson"]) for row in primary) > 0.54
        and min(float(row["rmse_gain_pct"]) for row in primary) > 18.4,
        "a K-NET to KiK-net external result degraded",
    )
    primary3 = next(row for row in primary if float(row["period_s"]) == 3.0)
    require(int(float(primary3["n_test_stations"])) == 677, "SA3 target station count changed")
    require(0.597 < float(primary3["pearson"]) < 0.599, "SA3 external correlation changed")
    require(20.7 < float(primary3["rmse_gain_pct"]) < 20.8, "SA3 external RMSE gain changed")
    require(
        0.541 < float(primary3["pearson_ci_low"]) < 0.543
        and 0.650 < float(primary3["pearson_ci_high"]) < 0.652,
        "SA3 external correlation interval changed",
    )
    require(
        13.2 < float(primary3["rmse_gain_pct_ci_low"]) < 13.4
        and 26.7 < float(primary3["rmse_gain_pct_ci_high"]) < 26.8,
        "SA3 external RMSE interval changed",
    )
    reverse3 = next(
        row
        for row in aggregate
        if float(row["period_s"]) == 3.0
        and row["source_network"] == "KiK-net"
        and row["target_network"] == "K-NET"
        and row["model"] == "physical_spatial_hgb"
    )
    require(0.461 < float(reverse3["pearson"]) < 0.463, "SA3 reverse correlation changed")
    require(
        float(reverse3["rmse_gain_pct_ci_low"]) < 0
        < float(reverse3["rmse_gain_pct_ci_high"]),
        "SA3 reverse-transfer uncertainty no longer crosses zero",
    )

    predictions = read_csv("jshis_cross_network_transfer_predictions.csv")
    require(len(predictions) == 119_424, f"unexpected cross-network prediction rows: {len(predictions)}")
    keys = {
        (
            row["period_s"],
            row["source_network"],
            row["target_network"],
            row["model"],
            row["fold"],
            row["siteid2"],
        )
        for row in predictions
    }
    require(len(keys) == len(predictions), "duplicate cross-network prediction rows")


def validate_temporal_network_transfer() -> None:
    metrics = read_csv("jshis_temporal_network_transfer_metrics.csv")
    require(len(metrics) == 96, f"unexpected temporal-transfer metric rows: {len(metrics)}")
    require(float_periods(metrics) == PERIODS, "temporal-transfer period coverage changed")
    require(
        {float(row["train_fraction"]) for row in metrics} == {0.7, 0.8, 0.9},
        "temporal-transfer split coverage changed",
    )
    primary = [
        row
        for row in metrics
        if float(row["train_fraction"]) == 0.8
        and row["source_network"] == "K-NET"
        and row["target_network"] == "KiK-net"
        and row["model"] == "physical_spatial_hgb"
    ]
    require(len(primary) == 8, "primary temporal-transfer period coverage changed")
    require(
        min(float(row["pearson_ci_low"]) for row in primary) > 0
        and min(float(row["rmse_gain_pct_ci_low"]) for row in primary) > 0,
        "a primary chronological confidence interval crosses zero",
    )
    primary3 = next(row for row in primary if float(row["period_s"]) == 3.0)
    require(int(float(primary3["n_test_events"])) == 256, "temporal SA3 test-event count changed")
    require(int(float(primary3["n_test_stations"])) == 547, "temporal SA3 target-station count changed")
    require(0.535 < float(primary3["pearson"]) < 0.537, "temporal SA3 correlation changed")
    require(19.3 < float(primary3["rmse_gain_pct"]) < 19.5, "temporal SA3 RMSE gain changed")
    require(
        0.468 < float(primary3["pearson_ci_low"]) < 0.470
        and 0.599 < float(primary3["pearson_ci_high"]) < 0.601,
        "temporal SA3 correlation interval changed",
    )
    require(
        13.5 < float(primary3["rmse_gain_pct_ci_low"]) < 13.7
        and 24.8 < float(primary3["rmse_gain_pct_ci_high"]) < 25.0,
        "temporal SA3 RMSE interval changed",
    )
    reverse3 = next(
        row
        for row in metrics
        if float(row["period_s"]) == 3.0
        and float(row["train_fraction"]) == 0.8
        and row["source_network"] == "KiK-net"
        and row["target_network"] == "K-NET"
        and row["model"] == "physical_spatial_hgb"
    )
    require(0.301 < float(reverse3["pearson"]) < 0.303, "temporal reverse correlation changed")
    require(
        float(reverse3["rmse_gain_pct"]) < 0
        and float(reverse3["rmse_gain_pct_ci_low"]) < 0 < float(reverse3["rmse_gain_pct_ci_high"]),
        "temporal reverse-direction boundary changed",
    )

    predictions = read_csv("jshis_temporal_network_transfer_predictions.csv")
    require(len(predictions) == 62_448, f"unexpected temporal prediction rows: {len(predictions)}")
    prediction_keys = {
        (
            row["period_s"],
            row["train_fraction"],
            row["source_network"],
            row["target_network"],
            row["model"],
            row["siteid2"],
        )
        for row in predictions
    }
    require(len(prediction_keys) == len(predictions), "duplicate temporal prediction rows")

    splits = read_csv("jshis_temporal_network_event_splits.csv")
    require(len(splits) == 30_648, f"unexpected temporal event-split rows: {len(splits)}")
    split_keys = {(row["period_s"], row["train_fraction"], row["eq_source_id"]) for row in splits}
    require(len(split_keys) == len(splits), "duplicate temporal event-split rows")
    expected_counts = {0.7: (893, 384), 0.8: (1_021, 256), 0.9: (1_149, 128)}
    grouped: dict[tuple[float, float], list[dict[str, str]]] = defaultdict(list)
    for row in splits:
        grouped[(float(row["period_s"]), float(row["train_fraction"]))].append(row)
    require(len(grouped) == 24, "temporal event-split group coverage changed")
    for (period, fraction), rows in grouped.items():
        require(period in PERIODS and fraction in expected_counts, "unexpected temporal split key")
        train = [row for row in rows if row["partition"] == "early_train"]
        test = [row for row in rows if row["partition"] == "late_test"]
        require((len(train), len(test)) == expected_counts[fraction], "temporal split event counts changed")
        require(max(row["origin_time"] for row in train) < min(row["origin_time"] for row in test), "temporal split leaks a later event into training")


def validate_hazard_impact_robustness() -> None:
    interval = read_csv("jshis_hazard_impact_interval_robustness.csv")
    require(len(interval) == 48 and float_periods(interval) == PERIODS, "interval robustness coverage changed")
    sa3_80 = next(
        row
        for row in interval
        if float(row["period_s"]) == 3.0 and float(row["confidence_level_pct"]) == 80.0
    )
    sa3_90 = next(
        row
        for row in interval
        if float(row["period_s"]) == 3.0 and float(row["confidence_level_pct"]) == 90.0
    )
    require(77.8 < float(sa3_80["empirical_coverage_pct"]) < 78.0, "SA3 80% coverage changed")
    require(8.3 < float(sa3_80["robust_direction_fraction_pct"]) < 8.5, "SA3 80% robust fraction changed")
    require(88.9 < float(sa3_90["empirical_coverage_pct"]) < 89.1, "SA3 90% coverage changed")
    require(1.9 < float(sa3_90["robust_direction_fraction_pct"]) < 2.1, "SA3 90% robust fraction changed")

    summary = read_csv("jshis_hazard_impact_independent_model_summary.csv")
    require(len(summary) == 8 and float_periods(summary) == PERIODS, "independent-field coverage changed")
    sa3 = next(row for row in summary if float(row["period_s"]) == 3.0)
    require(int(float(sa3["n_stations"])) == 639, "independent-field station count changed")
    require(0.735 < float(sa3["independent_model_pearson"]) < 0.737, "independent-field correlation changed")
    require(79.6 < float(sa3["direction_agreement_pct"]) < 79.7, "independent-field direction agreement changed")
    require(57.8 < float(sa3["material_direction_agreement_pct"]) < 58.0, "independent-field material agreement changed")
    require(0.053 < float(sa3["median_absolute_model_difference_log10"]) < 0.054, "independent-field difference changed")

    stations = read_csv("jshis_hazard_impact_independent_model_stations.csv")
    require(len(stations) == 5_112, f"unexpected independent-field station rows: {len(stations)}")
    keys = {(row["period_s"], row["siteid2"]) for row in stations}
    require(len(keys) == len(stations), "duplicate independent-field station rows")


def validate_model_complexity() -> None:
    rows = read_csv("jshis_spatial_model_complexity_sensitivity.csv")
    require(len(rows) == 288, f"unexpected model-complexity metric count: {len(rows)}")
    require({int(row["spatial_seed"]) for row in rows} == {20_260_710}, "complexity audit seed changed")
    settings = {
        "primary",
        "fewer_leaves",
        "more_leaves",
        "larger_minimum_leaf",
        "stronger_l2",
        "shorter_iteration_budget",
    }
    require({row["setting"] for row in rows} == settings, "model-complexity settings are incomplete")
    overall = [row for row in rows if row["scope"] == "overall"]
    require(len(overall) == 48 and float_periods(overall) == PERIODS, "complexity overall coverage mismatch")
    gains = [float(row["rmse_reduction_vs_zero_pct"]) for row in overall]
    require(7.0 < min(gains) < 7.2 and 19.2 < max(gains) < 19.4, "complexity gain range changed")
    sa3 = [row for row in overall if float(row["period_s"]) == 3.0]
    sa3_gains = [float(row["rmse_reduction_vs_zero_pct"]) for row in sa3]
    require(10.4 < min(sa3_gains) < 10.5 and 13.9 < max(sa3_gains) < 14.1, "SA3 complexity range changed")

    primary = {
        (float(row["period_s"]), row["scope"], int(row["fold"])): row
        for row in rows
        if row["setting"] == "primary"
    }
    released = {
        (float(row["period_s"]), row["scope"], int(row["fold"])): row
        for row in read_csv("jshis_event_adjusted_station_model_metrics.csv")
        if row["model"] == "physical_spatial_hgb"
    }
    require(primary.keys() == released.keys(), "complexity primary rows differ from released spatial metrics")
    for key in primary:
        for field in [
            "weighted_rmse_log10",
            "zero_baseline_rmse_log10",
            "rmse_reduction_vs_zero_pct",
            "observed_predicted_correlation",
            "prediction_centering_shift_log10",
        ]:
            require(
                abs(float(primary[key][field]) - float(released[key][field])) < 1e-9,
                f"complexity primary does not reproduce released metric {key} {field}",
            )


def validate_decomposition() -> None:
    rows = read_csv("jshis_event_station_decomposition_metrics.csv")
    unique = {(float(row["period_s"]), row["model"]) for row in rows}
    require(len(unique) == 24, f"expected 24 decompositions, found {len(unique)}")
    require(float_periods(rows) == PERIODS, "decomposition period coverage mismatch")
    maximum_change = max(float(row["max_parameter_change"]) for row in rows)
    require(maximum_change <= 1.01e-10, f"fixed effects not converged: {maximum_change}")

    terms = read_csv("jshis_event_adjusted_station_terms.csv")
    require(len(terms) == 45_120, f"unexpected station-term row count: {len(terms)}")
    require(
        {int(float(row["installation_situation_id"])) for row in terms} == {1},
        "non-surface station terms entered the primary analysis",
    )
    require({row["response_component"] for row in terms} == {"RotD100"}, "primary station terms are not RotD100")
    weighted_sum: dict[tuple[float, str], float] = defaultdict(float)
    weight: dict[tuple[float, str], float] = defaultdict(float)
    for row in terms:
        key = (float(row["period_s"]), row["model"])
        count = float(row["n_records"])
        value = float(row["station_effect_log10"])
        require(math.isfinite(value), "non-finite station term")
        weighted_sum[key] += count * value
        weight[key] += count
    largest_mean = max(abs(weighted_sum[key] / weight[key]) for key in weighted_sum)
    require(largest_mean < 1e-12, f"station terms are not zero-centred: {largest_mean}")


def validate_prediction() -> None:
    rows = read_csv("jshis_event_adjusted_station_model_metrics.csv")
    overall = [row for row in rows if row["scope"] == "overall" and row["model"] == "physical_spatial_hgb"]
    require(float_periods(overall) == PERIODS, "model period coverage mismatch")
    sa3 = next(row for row in overall if float(row["period_s"]) == 3.0)
    gain = float(sa3["rmse_reduction_vs_zero_pct"])
    correlation = float(sa3["observed_predicted_correlation"])
    require(12.5 < gain < 12.7, f"unexpected SA3 RMSE gain: {gain}")
    require(0.49 < correlation < 0.51, f"unexpected SA3 correlation: {correlation}")
    folds = [
        row
        for row in rows
        if row["scope"] == "fold" and row["model"] == "physical_spatial_hgb" and float(row["period_s"]) == 3.0
    ]
    require(len(folds) == 5, "missing SA3 spatial folds")
    require(min(float(row["rmse_reduction_vs_zero_pct"]) for row in folds) > 0, "a SA3 spatial fold does not improve")

    repeat = read_csv("jshis_event_holdout_station_repeatability.csv")
    require(len(repeat) == 48, f"unexpected event-holdout row count: {len(repeat)}")
    require({row["decomposition_method"] for row in repeat} == {"two_way_fixed_effects"}, "event holdout is not two-way")
    require({int(float(row["event_split_seed"])) for row in repeat} == {20_260_710}, "event split seed changed")
    require(
        max(float(row["train_max_parameter_change"]) for row in repeat) <= 1.01e-10
        and max(float(row["test_max_parameter_change"]) for row in repeat) <= 1.01e-10,
        "an event-holdout fixed-effect fit did not converge",
    )
    repeat3 = next(row for row in repeat if row["scope"] == "fold_mean" and float(row["period_s"]) == 3.0)
    require(0.88 < float(repeat3["train_test_station_correlation"]) < 0.90, "unexpected event-holdout correlation")
    require(67.0 < float(repeat3["rmse_reduction_vs_zero_pct"]) < 68.5, "unexpected event-holdout gain")


def validate_hazard() -> None:
    values = read_csv("jshis_event_adjusted_surface_spectrum_values.csv")
    require(len(values) == 52_096, f"unexpected response-spectrum row count: {len(values)}")
    value_keys = {
        (row["siteid2"], float(row["period_s"]), row["probability_level"])
        for row in values
    }
    require(len(value_keys) == len(values), "duplicate station-period-probability response-spectrum rows")

    rows = read_csv("jshis_event_adjusted_surface_spectrum_summary.csv")
    require(float_periods(rows) == PERIODS, "response-spectrum period coverage mismatch")
    sa3 = next(
        row
        for row in rows
        if float(row["period_s"]) == 3.0 and row["probability_level"] == "50y_10pct"
    )
    bounds = {
        "oof_multiplier_q05": (0.62, 0.63),
        "oof_multiplier_q50": (0.88, 0.90),
        "oof_multiplier_q95": (1.33, 1.35),
        "ergodic_surface_sa_g_q50": (0.080, 0.082),
        "adjusted_surface_sa_g_q50": (0.073, 0.076),
    }
    for column, (low, high) in bounds.items():
        value = float(sa3[column])
        require(low < value < high, f"unexpected {column}: {value}")


def validate_independent_gmpe() -> None:
    terms = read_csv("jshis_zhao2006_station_terms.csv")
    require(len(terms) == 15_040, f"unexpected Zhao station-term row count: {len(terms)}")
    require(
        {int(float(row["installation_situation_id"])) for row in terms} == {1},
        "non-surface records entered the Zhao station terms",
    )
    require({row["response_component"] for row in terms} == {"RotD50"}, "Zhao station terms are not RotD50")
    replication = read_csv("jshis_independent_gmpe_station_term_replication.csv")
    require(len(replication) == 8 and float_periods(replication) == PERIODS, "Zhao replication period coverage mismatch")
    sa3 = next(row for row in replication if float(row["period_s"]) == 3.0)
    require(0.77 < float(sa3["pearson_correlation"]) < 0.79, "unexpected MF2013-Zhao SA3 correlation")
    require(int(float(sa3["n_paired_stations"])) == 1_628, "unexpected Zhao paired-station count")

    repeat = read_csv("jshis_zhao2006_event_holdout_repeatability.csv")
    require(len(repeat) == 48, f"unexpected Zhao event-holdout row count: {len(repeat)}")
    require({row["decomposition_method"] for row in repeat} == {"two_way_fixed_effects"}, "Zhao event holdout is not two-way")
    require({int(float(row["event_split_seed"])) for row in repeat} == {20_260_710}, "Zhao event split seed changed")
    require(
        max(float(row["train_max_parameter_change"]) for row in repeat) <= 1.01e-10
        and max(float(row["test_max_parameter_change"]) for row in repeat) <= 1.01e-10,
        "a Zhao event-holdout fixed-effect fit did not converge",
    )
    repeat3 = next(row for row in repeat if row["scope"] == "fold_mean" and float(row["period_s"]) == 3.0)
    require(0.94 < float(repeat3["train_test_station_correlation"]) < 0.96, "unexpected Zhao event repeatability")

    primary_repeat = read_csv("jshis_event_holdout_station_repeatability.csv")
    primary_folds = {
        (float(row["period_s"]), int(float(row["fold"]))): (
            int(float(row["event_split_seed"])),
            int(float(row["n_train_events"])),
            int(float(row["n_test_events"])),
            int(float(row["n_paired_stations"])),
            int(float(row["test_record_weight"])),
        )
        for row in primary_repeat
        if row["scope"] == "fold"
    }
    zhao_folds = {
        (float(row["period_s"]), int(float(row["fold"]))): (
            int(float(row["event_split_seed"])),
            int(float(row["n_train_events"])),
            int(float(row["n_test_events"])),
            int(float(row["n_paired_stations"])),
            int(float(row["test_record_weight"])),
        )
        for row in repeat
        if row["scope"] == "fold"
    }
    require(primary_folds == zhao_folds, "MF2013 and Zhao event-holdout folds differ")
    metrics = read_csv("jshis_zhao2006_station_model_metrics.csv")
    model3 = next(
        row
        for row in metrics
        if row["scope"] == "overall"
        and row["model"] == "physical_spatial_hgb"
        and float(row["period_s"]) == 3.0
    )
    require(37.0 < float(model3["rmse_reduction_vs_zero_pct"]) < 38.5, "unexpected Zhao SA3 spatial gain")
    require(0.78 < float(model3["observed_predicted_correlation"]) < 0.81, "unexpected Zhao SA3 spatial correlation")


def validate_response_component() -> None:
    rows = read_csv("jshis_response_component_audit.csv")
    require(len(rows) == 8 and float_periods(rows) == PERIODS, "response-component period coverage mismatch")
    require(
        all(int(float(row["n_records_rotd100"])) == 222_664 for row in rows),
        "RotD100 response-component sample changed",
    )
    require(
        all(int(float(row["n_records_rotd50"])) == 222_664 for row in rows),
        "RotD50 response-component sample changed",
    )
    sa3 = next(row for row in rows if float(row["period_s"]) == 3.0)
    require(0.9985 < float(sa3["station_pearson"]) < 0.9987, "unexpected SA3 component correlation")
    require(
        0.0070 < float(sa3["station_difference_weighted_rmse_log10"]) < 0.0072,
        "unexpected SA3 component difference",
    )
    require(
        0.817 < float(sa3["record_rotd50_over_rotd100_q50"]) < 0.821,
        "unexpected SA3 RotD50/RotD100 ratio",
    )


def validate_path_stratification() -> None:
    rows = read_csv("jshis_path_stratification_stability.csv")
    require(len(rows) == 88 and float_periods(rows) == PERIODS, "path-stratification coverage mismatch")
    require(
        all(int(float(row["solver_nonconverged_components"])) == 0 for row in rows),
        "a path-stratum component did not converge",
    )
    require(
        max(float(row["solver_max_relative_normal_residual"]) for row in rows) < 1e-8,
        "path-stratum normal-equation residual is too large",
    )
    require(
        all("weighted_within_component_correlation" in row for row in rows),
        "path-stratum component-invariant correlation is missing",
    )

    sa3 = [row for row in rows if float(row["period_s"]) == 3.0]
    azimuth = [row for row in sa3 if row["stratification"] == "hypocentral_azimuth"]
    source = [row for row in sa3 if row["stratification"] == "source_type"]
    require(len(azimuth) == 4 and len(source) == 3, "SA3 path-stratum rows are incomplete")
    require(
        min(float(row["weighted_station_term_correlation"]) for row in azimuth) < 0.30,
        "low directional full-field agreement disappeared",
    )
    require(
        min(float(row["weighted_station_term_correlation"]) for row in source) > 0.92,
        "source-class station fields are no longer stable",
    )

    split = read_csv("jshis_path_stratification_split_half_repeatability.csv")
    require(len(split) == 165, f"unexpected path split-half row count: {len(split)}")
    require(float_periods(split) == {1.0, 2.0, 3.0}, "path split-half period coverage mismatch")
    require(
        all("weighted_split_half_correlation_within_component" in row for row in split),
        "component-invariant split-half correlation is missing",
    )
    directional = [
        row
        for row in split
        if float(row["period_s"]) == 3.0
        and row["stratification"] == "hypocentral_azimuth"
        and row["stratum"] == "000-090 deg"
    ]
    require(len(directional) == 5, "directional split-half repeats are incomplete")
    mean_directional = sum(
        float(row["weighted_split_half_correlation_within_component"]) for row in directional
    ) / len(directional)
    require(0.88 < mean_directional < 0.89, "directional within-component repeatability changed")
    sa3_azimuth = [
        row
        for row in split
        if float(row["period_s"]) == 3.0 and row["stratification"] == "hypocentral_azimuth"
    ]
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in sa3_azimuth:
        grouped[row["stratum"]].append(row)
    within_means = {
        stratum: sum(float(row["weighted_split_half_correlation_within_component"]) for row in block)
        / len(block)
        for stratum, block in grouped.items()
    }
    require(0.763 < min(within_means.values()) < 0.765, "unexpected minimum SA3 sector repeatability")
    require(0.968 < max(within_means.values()) < 0.970, "unexpected maximum SA3 sector repeatability")
    require(
        max(
            abs(
                float(row["weighted_split_half_correlation"])
                - float(row["weighted_split_half_correlation_within_component"])
            )
            for row in sa3_azimuth
        )
        < 0.04,
        "SA3 directional repeatability is sensitive to component alignment",
    )
    require(
        max(int(row["n_component_pairs"]) for row in split) > 1,
        "split-half component-pair audit did not exercise disconnected cases",
    )

    metrics = read_csv("jshis_balanced_station_model_metrics.csv")
    require(len(metrics) == 288 and float_periods(metrics) == PERIODS, "equal-stratum metric coverage mismatch")
    selected = [
        row
        for row in metrics
        if row["model"] == "physical_spatial_hgb"
        and row["scope"] == "overall"
        and float(row["period_s"]) in {1.0, 2.0, 3.0}
    ]
    require(len(selected) == 9, "equal-stratum 1--3 s summary is incomplete")
    source3 = next(
        row
        for row in selected
        if row["residual_model"] == "source_balanced" and float(row["period_s"]) == 3.0
    )
    require(8.9 < float(source3["rmse_reduction_vs_zero_pct"]) < 9.1, "unexpected source-balanced SA3 gain")
    balanced_folds = [
        row
        for row in metrics
        if row["model"] == "physical_spatial_hgb"
        and row["scope"] == "fold"
        and float(row["period_s"]) in {1.0, 2.0, 3.0}
    ]
    require(
        min(float(row["rmse_reduction_vs_zero_pct"]) for row in balanced_folds) < -60,
        "adverse equal-stratum spatial fold disappeared",
    )


def validate_uncertainty() -> None:
    intervals = read_csv("jshis_station_term_prediction_intervals.csv")
    require(len(intervals) == 13_024, f"unexpected station interval row count: {len(intervals)}")
    keys = {(row["siteid2"], float(row["period_s"])) for row in intervals}
    require(len(keys) == len(intervals), "duplicate station-period prediction intervals")
    require(
        all(float(row["lower_prediction_log10"]) <= float(row["point_prediction_log10"]) <= float(row["upper_prediction_log10"]) for row in intervals),
        "a station prediction interval does not contain its point estimate",
    )

    coverage = read_csv("jshis_station_term_interval_coverage.csv")
    overall = [row for row in coverage if row["scope"] == "overall"]
    require(float_periods(overall) == PERIODS, "uncertainty period coverage mismatch")
    sa3 = next(row for row in overall if float(row["period_s"]) == 3.0)
    require(88.5 < float(sa3["station_coverage_pct"]) < 89.5, "unexpected SA3 station interval coverage")
    require(88.5 < float(sa3["record_weighted_coverage_pct"]) < 89.5, "unexpected weighted SA3 coverage")
    require(2.8 < float(sa3["median_interval_factor_span"]) < 3.1, "unexpected SA3 interval span")

    hazard = read_csv("jshis_surface_spectrum_prediction_intervals.csv")
    require(len(hazard) == 52_096, f"unexpected propagated interval row count: {len(hazard)}")
    hazard_keys = {(row["siteid2"], float(row["period_s"]), row["probability_level"]) for row in hazard}
    require(len(hazard_keys) == len(hazard), "duplicate propagated spectrum intervals")
    require(
        all(
            float(row["adjusted_surface_sa_lower_g"])
            <= float(row["adjusted_surface_sa_point_g"])
            <= float(row["adjusted_surface_sa_upper_g"])
            for row in hazard
        ),
        "a propagated spectrum interval does not contain its point estimate",
    )


def validate_stress_tests() -> None:
    metrics = read_csv("jshis_station_transfer_stress_metrics.csv")
    require(len(metrics) == 168, f"unexpected transfer metric row count: {len(metrics)}")
    common_network = [
        row
        for row in metrics
        if row["validation"] == "network_transfer" and row["model"] == "common_feature_spatial_hgb"
    ]
    require(len(common_network) == 16 and float_periods(common_network) == PERIODS, "common-feature network coverage mismatch")
    require(min(float(row["rmse_reduction_vs_zero_pct"]) for row in common_network) > 0, "common-feature network transfer is not positive in every direction and period")

    full_region3 = [
        row
        for row in metrics
        if row["validation"] == "macroregion_leaveout"
        and row["model"] == "physical_spatial_hgb"
        and float(row["period_s"]) == 3.0
    ]
    require(len(full_region3) == 5, "missing SA3 macroregion tests")
    require(min(float(row["rmse_reduction_vs_zero_pct"]) for row in full_region3) > 0, "full SA3 model fails a macroregion")
    common_region3 = [
        row
        for row in metrics
        if row["validation"] == "macroregion_leaveout"
        and row["model"] == "common_feature_spatial_hgb"
        and float(row["period_s"]) == 3.0
    ]
    require(min(float(row["rmse_reduction_vs_zero_pct"]) for row in common_region3) < 0, "adverse common-feature regional result disappeared")

    event = read_csv("jshis_influential_event_stability.csv")
    require(len(event) == 18, f"unexpected event-stability row count: {len(event)}")
    single = [row for row in event if row["perturbation"] == "single_event_removal"]
    joint = [row for row in event if row["perturbation"].startswith("joint_top10")]
    require(len(single) == 10 and len(joint) == 8, "influential-event test coverage mismatch")
    require(min(float(row["weighted_station_term_correlation"]) for row in single) > 0.9999, "single-event stability degraded")
    require(min(float(row["weighted_station_term_correlation"]) for row in joint) > 0.9989, "joint-event stability degraded")


def main() -> None:
    validate_files()
    validate_manuscript()
    validate_supplementary_order()
    validate_references()
    validate_chinese_sync()
    validate_sample_selection()
    validate_esm_external()
    validate_source_category_response()
    validate_source_conditioned_fields()
    validate_sung2025_external_comparison()
    validate_mf2013_applicability()
    validate_kiknet_paired_sensor()
    validate_kiknet_spectral_shape()
    validate_cross_network_transfer()
    validate_temporal_network_transfer()
    validate_hazard_impact_robustness()
    validate_decomposition()
    validate_prediction()
    validate_model_complexity()
    validate_hazard()
    validate_independent_gmpe()
    validate_response_component()
    validate_path_stratification()
    validate_uncertainty()
    validate_stress_tests()
    print("event-adjusted release validation passed")


if __name__ == "__main__":
    main()
