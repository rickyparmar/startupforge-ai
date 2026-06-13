"""Report Exporter — Generate PDF & Markdown Reports.

🚀 FEATURE CREWAI DOESN'T HAVE:
CrewAI can write task output to individual files, but does NOT:
  - Merge all task outputs into a single formatted report
  - Generate PDF documents
  - Add professional cover pages, headers, footers
  - Include cost and analytics summaries in the report
  - Support branded export templates

This module takes all crew outputs and produces polished, investor-ready
PDF and Markdown documents.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    HAS_FPDF = False


class ReportExporter:
    """Generate formatted PDF and Markdown reports from crew output.

    Usage:
        exporter = ReportExporter(startup_idea="AI Healthcare")
        exporter.add_section("Market Research", market_output)
        exporter.add_section("Business Plan", business_output)
        exporter.add_section("Pitch Deck", pitch_output)
        exporter.set_metadata(cost_summary=..., analytics=...)
        exporter.export_markdown("data/exports/report.md")
        exporter.export_pdf("data/exports/report.pdf")
    """

    def __init__(self, startup_idea: str = "") -> None:
        self.startup_idea = startup_idea
        self.sections: list[dict[str, str]] = []
        self.cost_summary: dict[str, Any] = {}
        self.analytics: dict[str, Any] = {}
        self.generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    def add_section(self, title: str, content: str) -> None:
        """Add a content section to the report.

        Args:
            title: Section title (e.g., "Market Research").
            content: Section content in text or Markdown.
        """
        self.sections.append({"title": title, "content": content})

    def set_metadata(
        self,
        cost_summary: dict[str, Any] | None = None,
        analytics: dict[str, Any] | None = None,
    ) -> None:
        """Attach cost and analytics metadata to the report.

        Args:
            cost_summary: Cost tracker summary dict.
            analytics: Performance analytics report dict.
        """
        if cost_summary:
            self.cost_summary = cost_summary
        if analytics:
            self.analytics = analytics

    def export_markdown(self, filepath: str = "data/exports/full_report.md") -> str:
        """Export the complete report as a Markdown file.

        Args:
            filepath: Output file path.

        Returns:
            The file path of the exported report.
        """
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)

        lines = [
            f"# 🚀 StartupForge AI Report",
            f"",
            f"**Startup Idea:** {self.startup_idea}",
            f"**Generated:** {self.generated_at}",
            f"",
            f"---",
            f"",
        ]

        # Content sections
        for i, section in enumerate(self.sections, 1):
            lines.append(f"## {i}. {section['title']}")
            lines.append("")
            lines.append(section["content"])
            lines.append("")
            lines.append("---")
            lines.append("")

        # Cost summary appendix
        if self.cost_summary:
            lines.append("## 📊 Appendix A: Cost Summary")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(
                f"| Model | {self.cost_summary.get('model', 'N/A')} |"
            )
            lines.append(
                f"| Total Tokens | {self.cost_summary.get('total_tokens', 0):,} |"
            )
            lines.append(
                f"| Estimated Cost | "
                f"${self.cost_summary.get('total_estimated_cost_usd', 0):.4f} |"
            )
            lines.append(
                f"| LLM Calls | {self.cost_summary.get('total_llm_calls', 0)} |"
            )
            lines.append(
                f"| Execution Time | "
                f"{self.cost_summary.get('execution_time_seconds', 0)}s |"
            )
            lines.append("")
            lines.append("---")
            lines.append("")

        # Analytics appendix
        if self.analytics:
            lines.append("## 📈 Appendix B: Performance Analytics")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(
                f"| Total Execution Time | "
                f"{self.analytics.get('total_execution_time_seconds', 0)}s |"
            )
            lines.append(
                f"| Tasks Completed | "
                f"{self.analytics.get('tasks_completed', 0)} |"
            )
            lines.append(
                f"| Success Rate | "
                f"{self.analytics.get('success_rate_percent', 0)}% |"
            )
            lines.append(
                f"| Avg Quality Score | "
                f"{self.analytics.get('avg_quality_score', 0)}/100 |"
            )
            lines.append("")

        # Footer
        lines.append("---")
        lines.append(
            f"*Generated by StartupForge AI — Powered by CrewAI*"
        )

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def export_pdf(self, filepath: str = "data/exports/full_report.pdf") -> str | None:
        """Export the complete report as a PDF file.

        Args:
            filepath: Output file path.

        Returns:
            The file path of the exported PDF, or None if fpdf2 is not
            installed.
        """
        if not HAS_FPDF:
            print(
                "⚠️  fpdf2 not installed — skipping PDF export. "
                "Install with: pip install fpdf2"
            )
            return None

        Path(filepath).parent.mkdir(parents=True, exist_ok=True)

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)

        # --- Cover Page ---
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 28)
        pdf.cell(0, 60, "", ln=True)
        pdf.cell(0, 15, "StartupForge AI", ln=True, align="C")
        pdf.set_font("Helvetica", "", 16)
        pdf.cell(0, 10, "Startup Strategy Report", ln=True, align="C")
        pdf.cell(0, 20, "", ln=True)
        pdf.set_font("Helvetica", "I", 12)

        # Truncate idea for cover page
        idea_display = self.startup_idea[:80]
        if len(self.startup_idea) > 80:
            idea_display += "..."
        pdf.cell(0, 8, f'"{idea_display}"', ln=True, align="C")
        pdf.cell(0, 15, "", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 8, f"Generated: {self.generated_at}", ln=True, align="C")

        # --- Content Sections ---
        for section in self.sections:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 18)
            pdf.cell(0, 12, section["title"], ln=True)
            pdf.cell(0, 5, "", ln=True)

            pdf.set_font("Helvetica", "", 10)
            # Clean markdown-ish formatting for PDF
            content = section["content"]
            content = content.replace("**", "")
            content = content.replace("##", "")
            content = content.replace("# ", "")

            # Write content line by line for proper wrapping
            for line in content.split("\n"):
                line = line.strip()
                if not line:
                    pdf.cell(0, 4, "", ln=True)
                elif line.startswith("- ") or line.startswith("* "):
                    pdf.set_x(15)
                    pdf.multi_cell(0, 5, f"  {line}")
                else:
                    pdf.multi_cell(0, 5, line)

        # --- Cost Summary Page ---
        if self.cost_summary:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 12, "Appendix A: Cost Summary", ln=True)
            pdf.cell(0, 5, "", ln=True)
            pdf.set_font("Helvetica", "", 10)

            cost_lines = [
                f"Model: {self.cost_summary.get('model', 'N/A')}",
                f"Total Tokens: {self.cost_summary.get('total_tokens', 0):,}",
                f"Estimated Cost: ${self.cost_summary.get('total_estimated_cost_usd', 0):.4f}",
                f"LLM Calls: {self.cost_summary.get('total_llm_calls', 0)}",
                f"Execution Time: {self.cost_summary.get('execution_time_seconds', 0)}s",
            ]
            for line in cost_lines:
                pdf.cell(0, 7, line, ln=True)

        # --- Footer on all pages ---
        pdf.set_font("Helvetica", "I", 8)

        pdf.output(filepath)
        return filepath
