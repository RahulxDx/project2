"""
Patent Landscape Agent - Analyzes patent data for molecules and intellectual property
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
import os
from datetime import datetime, timedelta

class PatentAgent:
    """
    Agent that analyzes patent landscape for pharmaceutical molecules
    """
    
    def __init__(self):
        """Initialize the Patent Agent"""
        self.data_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'patent_data.csv')
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load patent data from CSV file"""
        try:
            self.data = pd.read_csv(self.data_file)
            # Convert date columns to datetime
            self.data['filing_date'] = pd.to_datetime(self.data['filing_date'])
            self.data['expiry_date'] = pd.to_datetime(self.data['expiry_date'])
            print(f"Patent Agent: Loaded {len(self.data)} records")
        except Exception as e:
            print(f"Patent Agent: Error loading data: {str(e)}")
            self.data = pd.DataFrame()
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """
        Analyze patent data for the given query
        
        Args:
            query: The research query (molecule name, company, etc.)
            
        Returns:
            Dictionary containing analysis results
        """
        print(f"Patent Agent: Analyzing query '{query}'")
        
        if self.data.empty:
            return {
                'summary': "No patent data available for analysis",
                'data': None,
                'insights': [],
                'recommendations': []
            }
        
        # Find relevant data based on query
        relevant_data = self._find_relevant_data(query)
        
        if relevant_data.empty:
            return {
                'summary': f"No specific patent data found for '{query}', but general patent landscape is available",
                'data': self.data.head(10),
                'insights': self._generate_general_insights(),
                'recommendations': self._generate_general_recommendations()
            }
        
        # Generate analysis
        summary = self._generate_summary(query, relevant_data)
        insights = self._generate_insights(relevant_data)
        recommendations = self._generate_recommendations(relevant_data)
        
        return {
            'summary': summary,
            'data': relevant_data,
            'insights': insights,
            'recommendations': recommendations
        }
    
    def _find_relevant_data(self, query: str) -> pd.DataFrame:
        """
        Find data relevant to the query
        
        Args:
            query: The research query
            
        Returns:
            DataFrame with relevant data
        """
        query_lower = query.lower()
        
        # Search in molecule names
        molecule_matches = self.data[
            self.data['molecule_name'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Search in assignee names
        assignee_matches = self.data[
            self.data['assignee'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Search in patent types
        type_matches = self.data[
            self.data['patent_type'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Combine matches
        relevant_data = pd.concat([molecule_matches, assignee_matches, type_matches]).drop_duplicates()
        
        return relevant_data
    
    def _generate_summary(self, query: str, data: pd.DataFrame) -> str:
        """
        Generate a summary of the patent analysis
        
        Args:
            query: The research query
            data: Relevant data for analysis
            
        Returns:
            Summary string
        """
        if data.empty:
            return f"No specific patent data found for '{query}'"
        
        total_patents = len(data)
        active_patents = len(data[data['status'] == 'Active'])
        expired_patents = len(data[data['status'] == 'Expired'])
        
        # Calculate years until expiry for active patents
        active_data = data[data['status'] == 'Active']
        if len(active_data) > 0:
            current_date = datetime.now()
            years_to_expiry = []
            for _, row in active_data.iterrows():
                years = (row['expiry_date'] - current_date).days / 365.25
                years_to_expiry.append(years)
            
            avg_years_to_expiry = np.mean(years_to_expiry)
            min_years_to_expiry = min(years_to_expiry)
        else:
            avg_years_to_expiry = 0
            min_years_to_expiry = 0
        
        summary_parts = [
            f"Patent landscape analysis for '{query}' reveals:",
            f"• Total patents: {total_patents}",
            f"• Active patents: {active_patents}",
            f"• Expired patents: {expired_patents}",
            f"• Average years to expiry: {avg_years_to_expiry:.1f}",
            f"• Earliest expiry: {min_years_to_expiry:.1f} years"
        ]
        
        # Add assignee insights
        if len(data) > 0:
            top_assignee = data['assignee'].value_counts().index[0]
            summary_parts.append(f"• Top assignee: {top_assignee}")
        
        return " ".join(summary_parts)
    
    def _generate_insights(self, data: pd.DataFrame) -> List[str]:
        """
        Generate patent insights from the data
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of insights
        """
        insights = []
        
        if data.empty:
            return insights
        
        # Patent status insights
        if len(data) > 0:
            status_counts = data['status'].value_counts()
            if 'Active' in status_counts.index:
                insights.append(f"{status_counts['Active']} active patents provide market protection")
            if 'Expired' in status_counts.index:
                insights.append(f"{status_counts['Expired']} expired patents create generic opportunities")
        
        # Patent type insights
        if len(data) > 0:
            type_counts = data['patent_type'].value_counts()
            if len(type_counts) > 0:
                dominant_type = type_counts.index[0]
                insights.append(f"Dominant patent type: {dominant_type}")
        
        # Assignee insights
        if len(data) > 0:
            assignee_counts = data['assignee'].value_counts()
            if len(assignee_counts) > 0:
                top_assignee = assignee_counts.index[0]
                insights.append(f"Leading patent holder: {top_assignee}")
        
        # Expiry insights
        active_data = data[data['status'] == 'Active']
        if len(active_data) > 0:
            current_date = datetime.now()
            expiring_soon = active_data[active_data['expiry_date'] <= current_date + timedelta(days=365*5)]
            if len(expiring_soon) > 0:
                insights.append(f"{len(expiring_soon)} patents expire within 5 years")
        
        # Claims insights
        if len(data) > 0:
            avg_claims = data['claims_count'].mean()
            insights.append(f"Average claims per patent: {avg_claims:.1f}")
        
        # Priority country insights
        if len(data) > 0:
            priority_countries = data['priority_country'].value_counts()
            if len(priority_countries) > 0:
                top_country = priority_countries.index[0]
                insights.append(f"Top priority country: {top_country}")
        
        return insights
    
    def _generate_recommendations(self, data: pd.DataFrame) -> List[str]:
        """
        Generate recommendations based on patent analysis
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if data.empty:
            return recommendations
        
        # Expiry recommendations
        active_data = data[data['status'] == 'Active']
        if len(active_data) > 0:
            current_date = datetime.now()
            expiring_soon = active_data[active_data['expiry_date'] <= current_date + timedelta(days=365*5)]
            if len(expiring_soon) > 0:
                recommendations.append("Monitor patents expiring within 5 years for generic opportunities")
        
        # Competition recommendations
        if len(data) > 0:
            assignee_counts = data['assignee'].value_counts()
            if len(assignee_counts) > 1:
                recommendations.append("Multiple assignees indicate competitive landscape")
        
        # Patent type recommendations
        if len(data) > 0:
            type_counts = data['patent_type'].value_counts()
            if 'Composition of Matter' in type_counts.index:
                recommendations.append("Composition of matter patents provide strongest protection")
            if 'Monoclonal Antibody' in type_counts.index:
                recommendations.append("Biologic patents require specialized manufacturing expertise")
        
        # Claims recommendations
        if len(data) > 0:
            high_claims = data[data['claims_count'] > 30]
            if len(high_claims) > 0:
                recommendations.append("High-claim patents may have broader protection scope")
        
        # General recommendations
        recommendations.extend([
            "Conduct freedom to operate analysis",
            "Monitor competitor patent filings",
            "Consider patent landscape mapping",
            "Evaluate licensing opportunities",
            "Assess patent invalidity risks"
        ])
        
        return recommendations
    
    def _generate_general_insights(self) -> List[str]:
        """Generate general patent insights when no specific data is found"""
        return [
            "Pharmaceutical patents typically last 20 years from filing",
            "Composition of matter patents provide strongest protection",
            "Biologic patents face biosimilar competition",
            "Patent expiry creates generic market opportunities",
            "International patent families provide global protection"
        ]
    
    def _generate_general_recommendations(self) -> List[str]:
        """Generate general recommendations when no specific data is found"""
        return [
            "Conduct comprehensive patent landscape analysis",
            "Monitor competitor patent portfolios",
            "Evaluate freedom to operate",
            "Consider patent licensing strategies",
            "Assess patent invalidity risks"
        ]
