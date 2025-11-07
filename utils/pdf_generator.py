"""
PDF Generator - Creates comprehensive PDF reports from agent analysis results
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import os
from datetime import datetime
import pandas as pd
from typing import Dict, Any, List

class PDFGenerator:
    """
    Generates comprehensive PDF reports from agent analysis results
    """
    
    def __init__(self):
        """Initialize the PDF Generator"""
        self.reports_dir = os.path.join(os.path.dirname(__file__), '..', 'reports')
        self._ensure_reports_dir()
    
    def _ensure_reports_dir(self):
        """Ensure the reports directory exists"""
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def generate_report(self, query: str, agent_results: Dict[str, Any]) -> str:
        """
        Generate a comprehensive PDF report from agent results
        
        Args:
            query: The research query
            agent_results: Results from all agents
            
        Returns:
            Path to the generated PDF file
        """
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_query = "".join(c for c in query if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = f"drug_analysis_{safe_query.replace(' ', '_')}_{timestamp}.pdf"
        filepath = os.path.join(self.reports_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Create custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        )
        
        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading3'],
            fontSize=14,
            spaceAfter=8,
            textColor=colors.darkgreen
        )
        
        # Build content
        story = []
        
        # Title page
        story.append(Paragraph("Agentic AI System for Drug Innovation Research", title_style))
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Analysis Report for: {query}", heading_style))
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", styles['Normal']))
        story.append(Spacer(1, 20))
        story.append(Paragraph("This report contains comprehensive analysis from multiple AI agents specializing in pharmaceutical research, including market intelligence, patent landscape, clinical trials, and regulatory insights.", styles['Normal']))
        story.append(PageBreak())
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(Spacer(1, 12))
        
        # Generate executive summary
        exec_summary = self._generate_executive_summary(query, agent_results)
        story.append(Paragraph(exec_summary, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Agent Results
        for agent_name, results in agent_results.items():
            if agent_name == 'Master Agent Synthesis':
                continue  # Skip synthesis as it's covered in executive summary
            
            story.append(Paragraph(f"{agent_name} Analysis", heading_style))
            story.append(Spacer(1, 12))
            
            # Agent summary
            if isinstance(results, dict) and 'summary' in results:
                story.append(Paragraph("Summary:", subheading_style))
                story.append(Paragraph(results['summary'], styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Agent data table
            if isinstance(results, dict) and 'data' in results and results['data'] is not None:
                if isinstance(results['data'], pd.DataFrame) and len(results['data']) > 0:
                    story.append(Paragraph("Data Summary:", subheading_style))
                    data_table = self._create_data_table(results['data'])
                    story.append(data_table)
                    story.append(Spacer(1, 12))
            
            # Agent insights
            if isinstance(results, dict) and 'insights' in results and results['insights']:
                story.append(Paragraph("Key Insights:", subheading_style))
                for insight in results['insights']:
                    story.append(Paragraph(f"• {insight}", styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Agent recommendations
            if isinstance(results, dict) and 'recommendations' in results and results['recommendations']:
                story.append(Paragraph("Recommendations:", subheading_style))
                for rec in results['recommendations']:
                    story.append(Paragraph(f"• {rec}", styles['Normal']))
                story.append(Spacer(1, 20))
            
            # Add page break between agents
            if agent_name != list(agent_results.keys())[-1]:
                story.append(PageBreak())
        
        # Synthesis and Conclusions
        story.append(Paragraph("Synthesis and Conclusions", heading_style))
        story.append(Spacer(1, 12))
        
        if 'Master Agent Synthesis' in agent_results:
            synthesis = agent_results['Master Agent Synthesis']
            if isinstance(synthesis, dict) and 'summary' in synthesis:
                story.append(Paragraph("Overall Analysis:", subheading_style))
                story.append(Paragraph(synthesis['summary'], styles['Normal']))
                story.append(Spacer(1, 12))
            
            if isinstance(synthesis, dict) and 'insights' in synthesis and synthesis['insights']:
                story.append(Paragraph("Cross-Agent Insights:", subheading_style))
                for insight in synthesis['insights']:
                    story.append(Paragraph(f"• {insight}", styles['Normal']))
                story.append(Spacer(1, 12))
            
            if isinstance(synthesis, dict) and 'recommendations' in synthesis and synthesis['recommendations']:
                story.append(Paragraph("Strategic Recommendations:", subheading_style))
                for rec in synthesis['recommendations']:
                    story.append(Paragraph(f"• {rec}", styles['Normal']))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph("Report generated by Agentic AI System for Drug Innovation Research", 
                              ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, alignment=TA_CENTER, textColor=colors.grey)))
        
        # Build PDF
        doc.build(story)
        
        print(f"PDF Generator: Report generated at {filepath}")
        return filepath
    
    def _generate_executive_summary(self, query: str, agent_results: Dict[str, Any]) -> str:
        """
        Generate executive summary from agent results
        
        Args:
            query: The research query
            agent_results: Results from all agents
            
        Returns:
            Executive summary string
        """
        summary_parts = [
            f"This comprehensive analysis of '{query}' was conducted using a multi-agent AI system specializing in pharmaceutical research. The analysis covers multiple dimensions including market intelligence, patent landscape, clinical trials, regulatory updates, and competitive intelligence.",
            "",
            "Key findings from the analysis include:"
        ]
        
        # Extract key findings from each agent
        for agent_name, results in agent_results.items():
            if agent_name == 'Master Agent Synthesis':
                continue
            
            if isinstance(results, dict) and 'summary' in results:
                summary_parts.append(f"• {agent_name}: {results['summary'][:200]}...")
        
        summary_parts.extend([
            "",
            "The analysis provides actionable insights for strategic decision-making in pharmaceutical research and development, market entry planning, and competitive positioning.",
            "",
            "This report should be used in conjunction with additional market research and expert consultation for comprehensive business planning."
        ])
        
        return " ".join(summary_parts)
    
    def _create_data_table(self, data: pd.DataFrame) -> Table:
        """
        Create a table from DataFrame data
        
        Args:
            data: DataFrame to convert to table
            
        Returns:
            ReportLab Table object
        """
        # Limit data to first 10 rows and key columns
        display_data = data.head(10)
        
        # Select key columns (limit to 5 columns for readability)
        if len(display_data.columns) > 5:
            # Select first 5 columns
            display_data = display_data.iloc[:, :5]
        
        # Convert DataFrame to list of lists
        table_data = [display_data.columns.tolist()] + display_data.values.tolist()
        
        # Create table
        table = Table(table_data, repeatRows=1)
        
        # Style the table
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        return table
    
    def _format_number(self, value: Any) -> str:
        """
        Format numbers for display in PDF
        
        Args:
            value: Value to format
            
        Returns:
            Formatted string
        """
        if isinstance(value, (int, float)):
            if isinstance(value, float):
                return f"{value:.2f}"
            else:
                return f"{value:,}"
        else:
            return str(value)
    
    def _truncate_text(self, text: str, max_length: int = 100) -> str:
        """
        Truncate text to maximum length
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            
        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text
        return text[:max_length-3] + "..."

