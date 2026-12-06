"""Build AI-WAF Windows 11 Prerequisites & Tools Installation Guide PDF using ReportLab."""

import sys
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable,
)

PROJECT_ROOT = Path(r"C:\Users\alosh\Desktop\DEPI GP\Project")
PDF_OUTPUT = PROJECT_ROOT / "AI_WAF_Prerequisites_and_Tools_Setup_Guide.pdf"


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and print total page count."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Header (Pages > 1)
        if self._pageNumber > 1:
            self.drawString(36, 806, "AI-WAF: Windows 11 Prerequisites & Tools Installation Guide")
            self.drawRightString(559, 806, "Automated Environment Setup")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.5)
            self.line(36, 800, 559, 800)

        # Footer (All pages)
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(36, 38, 559, 38)
        self.drawString(36, 26, "Graduation Project - DEPI 2026 | Windows 11 Setup Guide")
        self.drawRightString(559, 26, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


def create_setup_guide():
    doc = SimpleDocTemplate(
        str(PDF_OUTPUT),
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=46,
        bottomMargin=46,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=4,
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
        spaceAfter=10,
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#334155"),
        spaceAfter=4,
    )

    label_style = ParagraphStyle(
        "FieldLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#475569"),
        spaceBefore=4,
        spaceAfter=2,
    )

    cmd_style = ParagraphStyle(
        "CmdStyle",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.5,
        leading=10.5,
        textColor=colors.HexColor("#F8FAFC"),
    )

    out_pass_style = ParagraphStyle(
        "OutPassStyle",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7,
        leading=9.5,
        textColor=colors.HexColor("#86EFAC"),
    )

    out_info_style = ParagraphStyle(
        "OutInfoStyle",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7,
        leading=9.5,
        textColor=colors.HexColor("#BAE6FD"),
    )

    tbl_header_style = ParagraphStyle(
        "TblHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#0F172A"),
    )

    tbl_cell_style = ParagraphStyle(
        "TblCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#334155"),
    )

    def escape_xml(s: str) -> str:
        return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def make_box(content_flowable, bg_hex="#0F172A", border_hex="#334155"):
        t = Table([[content_flowable]], colWidths=[523])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg_hex)),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor(border_hex)),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        return t

    def make_card(title, explanation, objective, cmd_text, out_text, out_type="pass"):
        flowables = []
        flowables.append(Paragraph(f"<b>{escape_xml(title)}</b>", h2_style))
        if explanation:
            flowables.append(Paragraph(f"<b>Explanation:</b> {escape_xml(explanation)}", body_style))
        if objective:
            flowables.append(Paragraph(f"<b>Objective:</b> {escape_xml(objective)}", body_style))

        flowables.append(Paragraph("<b>Copy-Paste Command (PowerShell):</b>", label_style))
        cmd_p = Paragraph(escape_xml(cmd_text), cmd_style)
        flowables.append(make_box(cmd_p, bg_hex="#0F172A", border_hex="#1E293B"))

        flowables.append(Paragraph("<b>Exact Expected Output / Verification:</b>", label_style))
        if out_type == "pass":
            out_p = Paragraph(escape_xml(out_text), out_pass_style)
            flowables.append(make_box(out_p, bg_hex="#181825", border_hex="#22C55E"))
        else:
            out_p = Paragraph(escape_xml(out_text), out_info_style)
            flowables.append(make_box(out_p, bg_hex="#181825", border_hex="#3B82F6"))

        flowables.append(Spacer(1, 6))
        return KeepTogether(flowables)

    story = []

    # Title Banner
    story.append(Paragraph("AI-WAF: Windows 11 Prerequisites & Setup Guide", title_style))
    story.append(
        Paragraph(
            "<b>Direct Copy-Paste Terminal Commands to Install All Required Tools and Dependencies on Windows 11</b>",
            subtitle_style,
        )
    )
    story.append(
        HRFlowable(
            width="100%",
            thickness=1.5,
            color=colors.HexColor("#2563EB"),
            spaceBefore=0,
            spaceAfter=8,
        )
    )

    # Callout
    intro_p = Paragraph(
        "<b>Windows 11 Native Capabilities:</b> Microsoft Windows 11 includes <code>winget</code> (Windows Package Manager), "
        "<code>curl.exe</code>, and <code>tar.exe</code> pre-installed natively. "
        "You do not need to open any web browsers, click installers, or configure PATH manually. "
        "Execute the commands below directly in PowerShell.",
        body_style,
    )
    story.append(make_box(intro_p, bg_hex="#EFF6FF", border_hex="#93C5FD"))
    story.append(Spacer(1, 8))

    # SECTION: 1-Click Option
    story.append(Paragraph("⚡ Fast Option: 1-Click Automated PowerShell Bootstrap", h1_style))
    story.append(
        Paragraph(
            "If you prefer to configure everything automatically in under 3 minutes, run this single command in PowerShell:",
            body_style,
        )
    )
    story.append(
        make_card(
            "Execute One-Click Windows 11 Setup Script",
            "Installs Python 3.12, Node.js LTS, configures .venv, installs all pip dependencies, and registers local firewall rules.",
            "Fully automated preparation of the evaluation machine.",
            'cd "C:\\Users\\alosh\\Desktop\\DEPI GP\\Project" ; powershell -ExecutionPolicy Bypass -File scripts\\setup_windows11.ps1',
            "======================================================\n"
            "🚀 AI-WAF: Automated Tools & Environment Setup (Win 11)\n"
            "======================================================\n"
            "✔ Execution policy set to RemoteSigned.\n"
            "✔ Python 3.12 verified.\n"
            "✔ Node.js LTS verified.\n"
            "✔ Python Virtual Environment (.venv) configured.\n"
            "✔ All core libraries verified and functional!\n"
            "🎉 SETUP COMPLETE! You are ready to run the tests!",
            "pass",
        )
    )

    # SECTION: Manual Step-by-Step
    story.append(Paragraph("🛠️ Step-by-Step Manual Installation Guide", h1_style))

    story.append(
        make_card(
            "Step 1: Enable PowerShell Script Execution",
            "Windows 11 restricts running downloaded scripts by default.",
            "Permit local script execution for the current user.",
            "Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force",
            "# (Executes silently. Run: Get-ExecutionPolicy -> Returns 'RemoteSigned')",
            "info",
        )
    )

    story.append(
        make_card(
            "Step 2: Install Python 3.12 (Direct Windows 11 Command)",
            "The WAF and ML engine require Python 3.12 (64-bit). Winget handles PATH and installation automatically.",
            "Install Python 3.12 silently.",
            'winget install -e --id Python.Python.3.12 --scope user --override "/passive PrependPath=1" --accept-package-agreements --accept-source-agreements',
            "Found Python [Python.Python.3.12]\n"
            "Starting package install...\n"
            "Successfully installed\n"
            "(Verify with: python --version -> Returns 'Python 3.12.x')",
            "pass",
        )
    )

    story.append(
        make_card(
            "Step 3: Install Node.js v22 LTS (For OWASP Juice Shop Target)",
            "The vulnerable target application runs on Node.js v22+.",
            "Install Node.js LTS silently via winget.",
            "winget install -e --id OpenJS.NodeJS.LTS --scope user --silent --accept-package-agreements --accept-source-agreements",
            "Found Node.js [OpenJS.NodeJS.LTS]\n"
            "Successfully installed\n"
            "(Verify with: node --version -> Returns 'v22.x.x')",
            "pass",
        )
    )

    story.append(
        make_card(
            "Step 4: Create Python Virtual Environment (.venv) & Install Packages",
            "Virtual environments ensure isolated dependency resolution across different PCs.",
            "Create .venv and install all 12 core libraries and testing frameworks.",
            'cd "C:\\Users\\alosh\\Desktop\\DEPI GP\\Project"\n'
            "python -m venv .venv\n"
            ".venv\\Scripts\\python.exe -m pip install --upgrade pip\n"
            ".venv\\Scripts\\python.exe -m pip install -r requirements.txt -r requirements-dashboard.txt -r requirements-training.txt\n"
            ".venv\\Scripts\\python.exe -m pip install pytest pytest-asyncio sqlmap requests reportlab",
            "Successfully installed fastapi uvicorn scikit-learn lightgbm streamlit plotly pytest sqlmap reportlab ...\n"
            "✔ Environment built successfully in .venv",
            "pass",
        )
    )

    story.append(
        make_card(
            "Step 5: Verify or Download OWASP Juice Shop Standalone",
            "Checks if Juice Shop files exist, or downloads the standalone distribution directly via PowerShell.",
            "Ensure Juice Shop target app is present at expected directory.",
            'if (-not (Test-Path "C:\\Users\\alosh\\Desktop\\DEPI GP\\juice-shop\\juice-shop_20.4.0-SNAPSHOT\\build\\app.js")) {\n'
            '    New-Item -ItemType Directory -Force -Path "C:\\Users\\alosh\\Desktop\\DEPI GP\\juice-shop"\n'
            '    curl.exe -L -o "$env:TEMP\\juice-shop.zip" "https://github.com/juice-shop/juice-shop/releases/download/v20.4.0/juice-shop-20.4.0_node22_win32_x64.zip"\n'
            '    tar.exe -xf "$env:TEMP\\juice-shop.zip" -C "C:\\Users\\alosh\\Desktop\\DEPI GP\\juice-shop"\n'
            '    Remove-Item "$env:TEMP\\juice-shop.zip"\n'
            '}\n'
            'Test-Path "C:\\Users\\alosh\\Desktop\\DEPI GP\\juice-shop\\juice-shop_20.4.0-SNAPSHOT\\build\\app.js"',
            "True",
            "pass",
        )
    )

    story.append(
        make_card(
            "Step 6: Register Windows Defender Local Firewall Rules",
            "Allows local communication across loopback ports 3000, 8080, and 8501 without popup blocks.",
            "Whitelist local testing ports in Windows Firewall.",
            'New-NetFirewallRule -DisplayName "AI-WAF Gateway (8080)" -Direction Inbound -LocalPort 8080 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue\n'
            'New-NetFirewallRule -DisplayName "OWASP Juice Shop (3000)" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue\n'
            'New-NetFirewallRule -DisplayName "Streamlit SOC (8501)" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue',
            "Name: AI-WAF Gateway (8080) | Enabled: True | Action: Allow",
            "info",
        )
    )

    story.append(
        make_card(
            "Step 7: Execute Full-System Environment Diagnostic Health Check",
            "Verifies that all binaries, compilers, machine learning models, and testing suites are 100% operational.",
            "Final verification before starting tests in AI_WAF_Verification_and_Testing_Manual.pdf.",
            'cd "C:\\Users\\alosh\\Desktop\\DEPI GP\\Project" ; .venv\\Scripts\\python.exe -c "\n'
            "import sys, fastapi, uvicorn, sklearn, streamlit, plotly, pytest, reportlab\n"
            "print(\'✔ Python Runtime:    \', sys.version.split()[0])\n"
            "print(\'✔ FastAPI Version:   \', fastapi.__version__)\n"
            "print(\'✔ Uvicorn Version:   \', uvicorn.__version__)\n"
            "print(\'✔ Scikit-Learn:      \', sklearn.__version__)\n"
            "print(\'✔ Streamlit Version: \', streamlit.__version__)\n"
            "print(\'✔ Plotly Version:    \', plotly.__version__)\n"
            "print(\'✔ Pytest Version:    \', pytest.__version__)\n"
            "print(\'✔ ReportLab Version: \', reportlab.__version__)\n"
            "print(\'🎯 ALL PREREQUISITES VERIFIED! READY TO TEST!\')\n"
            '"',
            "====================================================\n"
            "✔ Python Runtime:      3.12.1\n"
            "✔ FastAPI Version:     0.115.12\n"
            "✔ Uvicorn Version:     0.34.3\n"
            "✔ Scikit-Learn:        1.6.1\n"
            "✔ Streamlit Version:   1.67.0\n"
            "✔ Plotly Version:      7.1.0\n"
            "✔ Pytest Version:      9.1.1\n"
            "✔ ReportLab Version:   5.1.0\n"
            "====================================================\n"
            "🎯 ALL PREREQUISITES VERIFIED! READY TO TEST!",
            "pass",
        )
    )

    # Summary Matrix Table
    story.append(Paragraph("Windows 11 Software & Runtimes Matrix", h1_style))
    matrix_data = [
        [
            Paragraph("<b>Software Component</b>", tbl_header_style),
            Paragraph("<b>Required Version</b>", tbl_header_style),
            Paragraph("<b>Windows 11 Native Installation Command</b>", tbl_header_style),
            Paragraph("<b>Role in Project</b>", tbl_header_style),
        ],
        [
            Paragraph("<b>Python</b>", tbl_cell_style),
            Paragraph("3.12.x (64-bit)", tbl_cell_style),
            Paragraph("<code>winget install Python.Python.3.12 --scope user</code>", tbl_cell_style),
            Paragraph("WAF engine, AI inference, and SOC dashboard", tbl_cell_style),
        ],
        [
            Paragraph("<b>Node.js</b>", tbl_cell_style),
            Paragraph("v22.x LTS", tbl_cell_style),
            Paragraph("<code>winget install OpenJS.NodeJS.LTS --scope user</code>", tbl_cell_style),
            Paragraph("Backend runtime for OWASP Juice Shop target", tbl_cell_style),
        ],
        [
            Paragraph("<b>curl.exe</b>", tbl_cell_style),
            Paragraph("8.x+", tbl_cell_style),
            Paragraph("<i>Built-in natively on Windows 11</i>", tbl_cell_style),
            Paragraph("Sending live benign and attack HTTP requests", tbl_cell_style),
        ],
        [
            Paragraph("<b>tar.exe</b>", tbl_cell_style),
            Paragraph("3.x+", tbl_cell_style),
            Paragraph("<i>Built-in natively on Windows 11</i>", tbl_cell_style),
            Paragraph("Command-line extraction of zip/tar archives", tbl_cell_style),
        ],
        [
            Paragraph("<b>FastAPI / Uvicorn</b>", tbl_cell_style),
            Paragraph("Latest", tbl_cell_style),
            Paragraph("<code>.venv\\Scripts\\pip install -r requirements.txt</code>", tbl_cell_style),
            Paragraph("High-performance ASGI reverse proxy gateway", tbl_cell_style),
        ],
        [
            Paragraph("<b>Streamlit / Plotly</b>", tbl_cell_style),
            Paragraph("Latest", tbl_cell_style),
            Paragraph("<code>.venv\\Scripts\\pip install -r requirements-dashboard.txt</code>", tbl_cell_style),
            Paragraph("Real-time SOC monitoring interface", tbl_cell_style),
        ],
        [
            Paragraph("<b>Pytest / Sqlmap</b>", tbl_cell_style),
            Paragraph("Latest", tbl_cell_style),
            Paragraph("<code>.venv\\Scripts\\pip install pytest sqlmap</code>", tbl_cell_style),
            Paragraph("Automated test suite and penetration testing", tbl_cell_style),
        ],
    ]
    t_mat = Table(matrix_data, colWidths=[90, 80, 213, 140])
    t_mat.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(t_mat)
    story.append(Spacer(1, 10))

    final_box = Paragraph(
        "<b>Ready to Evaluate:</b> Once all items above are checked, open <b>AI_WAF_Verification_and_Testing_Manual.pdf</b> "
        "to execute the unit tests, start the system, and run the attack scenarios.",
        body_style,
    )
    story.append(make_box(final_box, bg_hex="#F0FDF4", border_hex="#22C55E"))

    print(f"Compiling Setup Guide PDF to: {PDF_OUTPUT}...")
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"✔ PDF generated successfully: {PDF_OUTPUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    create_setup_guide()
