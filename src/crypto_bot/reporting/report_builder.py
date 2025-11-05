"""Reporting utilities for generating HTML/PDF reports."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import plotly.graph_objects as go
from jinja2 import Environment, PackageLoader, select_autoescape

from ..utils.types import AnalysisSummary


class ReportBuilder:
    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = output_dir or Path("data/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.env = Environment(
            loader=PackageLoader("crypto_bot", "templates"),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def _build_chart(self, df, summary: AnalysisSummary) -> str:
        fig = go.Figure(
            data=[
                go.Candlestick(
                    x=df.index,
                    open=df["open"],
                    high=df["high"],
                    low=df["low"],
                    close=df["close"],
                    name="Price",
                )
            ]
        )

        for window in summary.indicators.ema:
            fig.add_trace(go.Scatter(x=df.index, y=df[f"ema_{window}"], name=f"EMA {window}"))

        fig.update_layout(title=f"{summary.asset} {summary.timeframe} Analysis", xaxis_title="Time", yaxis_title="Price")
        return fig.to_html(full_html=False)

    def build_html(self, summary: AnalysisSummary, df, *, chart_html: Optional[str] = None) -> Path:
        template = self.env.get_template("report.html")
        chart_html = chart_html or self._build_chart(df, summary)
        html = template.render(summary=summary, chart_html=chart_html)
        output_path = self.output_dir / f"{summary.asset.replace('/', '_')}_{summary.timeframe}.html"
        output_path.write_text(html, encoding="utf-8")
        return output_path

    def build_pdf(self, html_path: Path) -> Path | None:
        try:
            from weasyprint import HTML
        except Exception:
            return None

        pdf_path = html_path.with_suffix(".pdf")
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return pdf_path


__all__ = ["ReportBuilder"]
