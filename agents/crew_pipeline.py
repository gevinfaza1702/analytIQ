"""
AnalytIQ - CrewAI Pipeline
Orchestrates the 9-agent analysis pipeline using CrewAI.
Chains: Data Quality → Analysis → Anomaly → Insights → Predictions → Strategy → Competitive → Visualization → Report
"""

from crewai import Crew, Task, Process
from agents.llm_config import get_crewai_llm
from agents.agent_definitions import create_agents


def run_analysis_pipeline(
    data_profile: str,
    data_sample: str,
    document_text: str = "",
    language: str = "english",
    progress_callback=None,
) -> dict:
    """
    Run the full 9-agent analysis pipeline.

    Args:
        data_profile: Text summary of data profiling results
        data_sample: Sample data rows as text
        document_text: Extracted text from uploaded documents (PDF/Word/PPT)
        language: "english" or "indonesian"
        progress_callback: Optional function(step_name, status) for UI updates

    Returns:
        dict with results from each agent step
    """

    # Initialize LLM and 9 agents
    llm = get_crewai_llm()
    agents = create_agents(llm)

    # Combine context
    full_context = _build_context(data_profile, data_sample, document_text)

    # Language instruction
    if language == "indonesian":
        lang_instruction = (
            "\n\nIMPORTANT: You MUST write your ENTIRE response in Bahasa Indonesia. "
            "All analysis, insights, strategies, and recommendations must be in Bahasa Indonesia. "
            "Do NOT write in English."
        )
    else:
        lang_instruction = (
            "\n\nIMPORTANT: Write your entire response in English."
        )

    # ============================================================
    # Task 1: Data Quality Audit (NEW)
    # ============================================================
    if progress_callback:
        progress_callback("data_quality", "running")

    task_quality = Task(
        description=(
            f"Audit the data quality of the following dataset. Assess completeness, "
            f"accuracy, consistency, and validity. Identify missing values, duplicates, "
            f"formatting issues, and data type mismatches. Provide a data quality score "
            f"and specific cleaning recommendations.\n\n"
            f"DATA CONTEXT:\n{full_context}"
            f"{lang_instruction}"
        ),
        expected_output=(
            "A data quality audit report with:\n"
            "1. Overall data quality score (0-100%)\n"
            "2. Completeness assessment (missing values per column)\n"
            "3. Consistency check (formatting issues, type mismatches)\n"
            "4. Duplicate detection results\n"
            "5. Top 5 specific cleaning recommendations\n"
            "6. Impact assessment of quality issues on analysis reliability"
        ),
        agent=agents["data_quality_auditor"],
    )

    # ============================================================
    # Task 2: Deep Data Analysis
    # ============================================================
    if progress_callback:
        progress_callback("data_analysis", "running")

    task_analyze = Task(
        description=(
            f"Analyze the following dataset thoroughly. Identify patterns, trends, "
            f"anomalies, outliers, and key statistics. Perform a comprehensive "
            f"exploratory data analysis. Consider the data quality findings.\n\n"
            f"DATA CONTEXT:\n{full_context}"
            f"{lang_instruction}"
        ),
        expected_output=(
            "A detailed analysis report covering:\n"
            "1. Dataset summary and structure\n"
            "2. Key statistical findings\n"
            "3. Patterns and trends identified\n"
            "4. Anomalies and outliers detected\n"
            "5. Data quality observations\n"
            "6. Initial hypotheses based on the data"
        ),
        agent=agents["data_analyst"],
        context=[task_quality],
    )

    # ============================================================
    # Task 3: Anomaly Detection (NEW)
    # ============================================================
    if progress_callback:
        progress_callback("anomaly_detection", "running")

    task_anomaly = Task(
        description=(
            "Based on the data analysis, perform deep anomaly detection. "
            "Identify statistical outliers, unusual patterns, and suspicious data points. "
            "For each anomaly found, determine if it's an error, a genuine exception, "
            "or a potential fraud/risk indicator. Provide root cause analysis."
            f"{lang_instruction}"
        ),
        expected_output=(
            "An anomaly detection report with:\n"
            "1. Summary of anomalies found (count, severity)\n"
            "2. Classification of each anomaly (error/genuine/suspicious)\n"
            "3. Root cause analysis for top anomalies\n"
            "4. Statistical methods used (IQR, Z-Score, etc.)\n"
            "5. Impact assessment of anomalies on overall analysis\n"
            "6. Recommendations for handling each anomaly"
        ),
        agent=agents["anomaly_hunter"],
        context=[task_analyze],
    )

    # ============================================================
    # Task 4: Business Insights
    # ============================================================
    if progress_callback:
        progress_callback("generating_insights", "running")

    task_insights = Task(
        description=(
            "Based on the data analysis and anomaly findings, generate clear and "
            "actionable business insights. Transform technical findings into meaningful "
            "business implications. Focus on the 'so what?' behind each finding."
            f"{lang_instruction}"
        ),
        expected_output=(
            "A structured insights report with:\n"
            "1. Top 5-10 key business insights (ranked by impact)\n"
            "2. Business implications of each insight\n"
            "3. Potential opportunities identified\n"
            "4. Risk factors or concerns\n"
            "5. Summary of most critical findings"
        ),
        agent=agents["insight_generator"],
        context=[task_analyze, task_anomaly],
    )

    # ============================================================
    # Task 5: Predictive Analysis (NEW)
    # ============================================================
    if progress_callback:
        progress_callback("predictive_analysis", "running")

    task_prediction = Task(
        description=(
            "Based on the analysis and insights, identify predictive opportunities. "
            "Determine which metrics can be forecasted, what trends will continue, "
            "and what business outcomes can be predicted. Provide specific projections "
            "with confidence levels and recommended ML models."
            f"{lang_instruction}"
        ),
        expected_output=(
            "A predictive analysis report with:\n"
            "1. Forecasting opportunities identified\n"
            "2. Trend projections (short-term & long-term)\n"
            "3. Recommended ML models for each prediction\n"
            "4. Confidence levels and limitations\n"
            "5. Key variables/features for prediction\n"
            "6. Expected ROI from implementing predictions"
        ),
        agent=agents["predictive_analyst"],
        context=[task_analyze, task_insights],
    )

    # ============================================================
    # Task 6: Strategic Recommendations
    # ============================================================
    if progress_callback:
        progress_callback("building_strategy", "running")

    task_strategy = Task(
        description=(
            "Based on all insights, anomaly findings, and predictions, design a "
            "comprehensive and actionable strategy with clear recommendations. "
            "Include specific action items, priorities, timelines, and KPIs to track."
            f"{lang_instruction}"
        ),
        expected_output=(
            "A strategic recommendation report with:\n"
            "1. Executive summary of recommendations\n"
            "2. Top 5 strategic priorities with action items\n"
            "3. Implementation timeline (short-term, mid-term, long-term)\n"
            "4. KPIs and success metrics for each recommendation\n"
            "5. Risk assessment and mitigation strategies\n"
            "6. Resource requirements estimation"
        ),
        agent=agents["strategy_architect"],
        context=[task_analyze, task_insights, task_prediction],
    )

    # ============================================================
    # Task 7: Competitive & Industry Context (NEW)
    # ============================================================
    if progress_callback:
        progress_callback("competitive_research", "running")

    task_competitive = Task(
        description=(
            "Based on the data analysis and strategic recommendations, provide "
            "competitive and industry context. Benchmark the findings against "
            "industry standards, identify competitive advantages and gaps, and "
            "recommend market positioning strategies."
            f"{lang_instruction}"
        ),
        expected_output=(
            "A competitive intelligence report with:\n"
            "1. Industry benchmarking (how data compares to standards)\n"
            "2. Competitive advantages identified from the data\n"
            "3. Gaps and weaknesses relative to industry norms\n"
            "4. Market positioning recommendations\n"
            "5. Industry trend alignment assessment\n"
            "6. Competitive threats and opportunities"
        ),
        agent=agents["competitive_researcher"],
        context=[task_analyze, task_insights, task_strategy],
    )

    # ============================================================
    # Task 8: Visualization Recommendations
    # ============================================================
    if progress_callback:
        progress_callback("visualization", "running")

    task_visualization = Task(
        description=(
            "Based on all analysis results, recommend the most effective data "
            "visualizations. For each visualization, provide:\n"
            "- Chart type and why it's appropriate\n"
            "- Exact Python matplotlib/seaborn code to generate it\n"
            "- What insight the chart communicates\n\n"
            "Generate at least 4-6 visualization recommendations. "
            "The code should be complete and runnable, assuming the data is in a "
            "pandas DataFrame called 'df'."
            f"{lang_instruction}"
        ),
        expected_output=(
            "A visualization plan with 4-6 charts:\n"
            "For each chart:\n"
            "1. Chart title and type\n"
            "2. What it shows / key insight\n"
            "3. Complete Python code (matplotlib/seaborn)\n"
            "4. Interpretation guide"
        ),
        agent=agents["visualization_advisor"],
        context=[task_analyze, task_insights, task_anomaly],
    )

    # ============================================================
    # Task 9: Executive Report Compilation
    # ============================================================
    if progress_callback:
        progress_callback("writing_report", "running")

    task_report = Task(
        description=(
            "Compile ALL previous results — data quality audit, analysis, anomaly "
            "detection, insights, predictions, strategy, competitive research, and "
            "visualization recommendations — into a polished professional report. "
            "Structure it clearly with sections and subsections. "
            "Write in a professional but accessible tone."
            f"{lang_instruction}"
        ),
        expected_output=(
            "A complete executive report with these sections:\n"
            "1. Executive Summary (1 paragraph)\n"
            "2. Data Quality Assessment\n"
            "3. Data Overview & Key Findings\n"
            "4. Anomaly Detection Results\n"
            "5. Business Insights\n"
            "6. Predictive Analysis & Forecasts\n"
            "7. Strategic Recommendations\n"
            "8. Competitive & Industry Context\n"
            "9. Recommended Visualizations\n"
            "10. Conclusion & Next Steps"
        ),
        agent=agents["report_writer"],
        context=[
            task_quality, task_analyze, task_anomaly, task_insights,
            task_prediction, task_strategy, task_competitive, task_visualization,
        ],
    )

    # ============================================================
    # Build and Run 9-Agent Crew
    # ============================================================

    crew = Crew(
        agents=list(agents.values()),
        tasks=[
            task_quality, task_analyze, task_anomaly, task_insights,
            task_prediction, task_strategy, task_competitive,
            task_visualization, task_report,
        ],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()

    # ---- Collect Results ----
    results = {
        "data_quality": task_quality.output.raw if task_quality.output else "",
        "analysis": task_analyze.output.raw if task_analyze.output else "",
        "anomalies": task_anomaly.output.raw if task_anomaly.output else "",
        "insights": task_insights.output.raw if task_insights.output else "",
        "predictions": task_prediction.output.raw if task_prediction.output else "",
        "strategy": task_strategy.output.raw if task_strategy.output else "",
        "competitive": task_competitive.output.raw if task_competitive.output else "",
        "visualizations": task_visualization.output.raw if task_visualization.output else "",
        "report": task_report.output.raw if task_report.output else "",
        "full_output": result.raw if result else "",
    }

    if progress_callback:
        progress_callback("completed", "done")

    return results


def _build_context(data_profile: str, data_sample: str, document_text: str = "") -> str:
    """Build a combined context string for the agents."""
    parts = []

    if data_profile:
        parts.append("=== DATA PROFILE ===\n" + data_profile)

    if data_sample:
        parts.append("=== SAMPLE DATA (First rows) ===\n" + data_sample)

    if document_text:
        max_doc_len = 5000
        if len(document_text) > max_doc_len:
            document_text = document_text[:max_doc_len] + "\n... (truncated)"
        parts.append("=== UPLOADED DOCUMENT TEXT ===\n" + document_text)

    return "\n\n".join(parts)
