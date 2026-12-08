
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def generate_report(gap_results, quality_results):

    filename = "knowledge_gap_report.pdf"

    pdf = SimpleDocTemplate(
        filename,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph(
            "AI-Based Knowledge Gap Analysis Report",
            styles["Title"]
        )
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            "Concept Coverage Analysis",
            styles["Heading2"]
        )
    )

    table_data = [
        ["Concept", "Status", "Similarity"]
    ]

    for item in gap_results:

        table_data.append([
            item["concept"],
            item["status"],
            str(item["similarity"])
        ])

    table = Table(table_data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    content.append(table)
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            "Section Readability Analysis",
            styles["Heading2"]
        )
    )

    for item in quality_results:

        content.append(
            Paragraph(
                f"{item['section']}: "
                f"{item['readability']} readability "
                f"({item['word_count']} words)",
                styles["BodyText"]
            )
        )

        content.append(Spacer(1, 8))

    pdf.build(content)

    with open(filename, "rb") as file:
        return file.read()
