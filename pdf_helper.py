"""
PDF Helper Module
Handles generation of expense reports in PDF format using ReportLab.
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import io


def generate_expense_pdf(df, summary):
    """
    Generate a PDF report of expenses.
    
    Args:
        df: DataFrame containing expense data
        summary: Dictionary containing summary statistics
    
    Returns:
        bytes: PDF file as bytes buffer
    """
    # Create a BytesIO buffer to hold the PDF
    buffer = io.BytesIO()
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = styles['Normal']
    
    # Title
    title = Paragraph("Expense Report", title_style)
    elements.append(title)
    
    # Generation date
    date_text = f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
    date_para = Paragraph(date_text, normal_style)
    elements.append(date_para)
    elements.append(Spacer(1, 20))
    
    # Summary Section
    summary_heading = Paragraph("Summary", heading_style)
    elements.append(summary_heading)
    
    # Summary data as table
    summary_data = [
        ['Total Expenses:', f"{summary['num_expenses']}"],
        ['Total Amount Spent:', f"₹{summary['total_spent']:.2f}"],
        ['Average Expense:', f"₹{summary['average_expense']:.2f}"],
        ['Highest Spending Category:', f"{summary['highest_category']}"],
        ['Amount in Highest Category:', f"₹{summary['highest_category_amount']:.2f}"]
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 30))
    
    # Expenses Table
    expenses_heading = Paragraph("Detailed Expenses", heading_style)
    elements.append(expenses_heading)
    elements.append(Spacer(1, 10))
    
    if df.empty:
        no_data = Paragraph("No expenses recorded.", normal_style)
        elements.append(no_data)
    else:
        # Prepare table data
        table_data = [['Date', 'Category', 'Description', 'Amount']]
        
        # Add expense rows
        for _, row in df.iterrows():
            table_data.append([
                row['date'].strftime('%Y-%m-%d'),
                str(row['category']),
                str(row['description'])[:40],  # Truncate long descriptions
                f"${row['amount']:.2f}"
            ])
        
        # Create the table
        expense_table = Table(table_data, colWidths=[1.2*inch, 1.3*inch, 2.5*inch, 1*inch])
        
        # Style the table
        table_style = TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            
            # Data rows
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),  # Date
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),  # Category
            ('ALIGN', (2, 1), (2, -1), 'LEFT'),  # Description
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'), # Amount
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ])
        
        expense_table.setStyle(table_style)
        elements.append(expense_table)
    
    # Footer
    elements.append(Spacer(1, 30))
    footer_text = "This report was generated by Expense Tracker App"
    footer = Paragraph(footer_text, ParagraphStyle(
        'Footer',
        parent=normal_style,
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    ))
    elements.append(footer)
    
    # Build the PDF
    doc.build(elements)
    
    # Get the PDF from the buffer
    buffer.seek(0)
    return buffer.getvalue()


def create_download_link(pdf_bytes, filename="expense_report.pdf"):
    """
    Helper function to create a downloadable link for the PDF.
    (This is used in Streamlit's download_button)
    
    Args:
        pdf_bytes: PDF content as bytes
        filename: Name for the downloaded file
    
    Returns:
        tuple: (pdf_bytes, filename) ready for Streamlit download_button
    """
    return pdf_bytes, filename
