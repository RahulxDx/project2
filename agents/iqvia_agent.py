"""
IQVIA Insights Agent - Analyzes therapy area trends and market data
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
import os

class IQVIAAgent:
    """
    Agent that analyzes IQVIA market data for therapy area trends and insights
    """
    
    def __init__(self):
        """Initialize the IQVIA Agent"""
        self.data_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'iqvia_data.csv')
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load IQVIA data from CSV file"""
        try:
            self.data = pd.read_csv(self.data_file)
            print(f"IQVIA Agent: Loaded {len(self.data)} records")
        except Exception as e:
            print(f"IQVIA Agent: Error loading data: {str(e)}")
            self.data = pd.DataFrame()
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """
        Analyze market data for the given query
        
        Args:
            query: The research query (molecule name, therapy area, etc.)
            
        Returns:
            Dictionary containing analysis results
        """
        print(f"IQVIA Agent: Analyzing query '{query}'")
        
        if self.data.empty:
            return {
                'summary': "No market data available for analysis",
                'data': None,
                'insights': [],
                'recommendations': []
            }
        
        # Find relevant data based on query
        relevant_data = self._find_relevant_data(query)
        
        if relevant_data.empty:
            return {
                'summary': f"No specific market data found for '{query}', but general market trends are available",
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
        
        # Search in therapy areas
        therapy_matches = self.data[
            self.data['therapy_area'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Combine matches
        relevant_data = pd.concat([molecule_matches, therapy_matches]).drop_duplicates()
        
        return relevant_data
    
    def _generate_summary(self, query: str, data: pd.DataFrame) -> str:
        """
        Generate a summary of the market analysis
        
        Args:
            query: The research query
            data: Relevant data for analysis
            
        Returns:
            Summary string
        """
        if data.empty:
            return f"No specific market data found for '{query}'"
        
        total_market_size = data['market_size_billion'].sum()
        avg_growth_rate = data['growth_rate_percent'].mean()
        total_competitors = data['competitor_count'].sum()
        
        summary_parts = [
            f"Market analysis for '{query}' reveals:",
            f"• Total market size: ${total_market_size:.1f}B",
            f"• Average growth rate: {avg_growth_rate:.1f}%",
            f"• Total competitors: {total_competitors}",
            f"• Molecules analyzed: {len(data)}"
        ]
        
        # Add specific insights based on data
        if len(data) > 0:
            top_molecule = data.loc[data['market_size_billion'].idxmax()]
            summary_parts.append(f"• Leading molecule: {top_molecule['molecule_name']} (${top_molecule['market_size_billion']:.1f}B)")
        
        return " ".join(summary_parts)
    
    def _generate_insights(self, data: pd.DataFrame) -> List[str]:
        """
        Generate market insights from the data
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of insights
        """
        insights = []
        
        if data.empty:
            return insights
        
        # Market size insights
        if len(data) > 0:
            max_market = data['market_size_billion'].max()
            min_market = data['market_size_billion'].min()
            insights.append(f"Market size ranges from ${min_market:.1f}B to ${max_market:.1f}B")
        
        # Growth rate insights
        if len(data) > 0:
            high_growth = data[data['growth_rate_percent'] > 10]
            if len(high_growth) > 0:
                insights.append(f"{len(high_growth)} molecules show high growth (>10%)")
        
        # Competition insights
        if len(data) > 0:
            avg_competitors = data['competitor_count'].mean()
            insights.append(f"Average competitor count: {avg_competitors:.1f}")
        
        # Patent insights
        if len(data) > 0:
            recent_launches = data[data['launch_year'] >= 2020]
            if len(recent_launches) > 0:
                insights.append(f"{len(recent_launches)} molecules launched since 2020")
        
        # Market share insights
        if len(data) > 0:
            dominant_molecules = data[data['market_share_percent'] > 20]
            if len(dominant_molecules) > 0:
                insights.append(f"{len(dominant_molecules)} molecules have >20% market share")
        
        return insights
    
    def _generate_recommendations(self, data: pd.DataFrame) -> List[str]:
        """
        Generate recommendations based on market analysis
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if data.empty:
            return recommendations
        
        # High growth opportunities
        high_growth = data[data['growth_rate_percent'] > 15]
        if len(high_growth) > 0:
            recommendations.append("Focus on high-growth therapy areas (>15% growth)")
        
        # Low competition opportunities
        low_competition = data[data['competitor_count'] < 10]
        if len(low_competition) > 0:
            recommendations.append("Explore low-competition markets (<10 competitors)")
        
        # Recent launches
        recent_launches = data[data['launch_year'] >= 2020]
        if len(recent_launches) > 0:
            recommendations.append("Monitor recent market entrants for partnership opportunities")
        
        # Market share opportunities
        low_market_share = data[data['market_share_percent'] < 10]
        if len(low_market_share) > 0:
            recommendations.append("Identify molecules with low market share for competitive advantage")
        
        # General recommendations
        recommendations.extend([
            "Conduct regular market sizing updates",
            "Monitor competitor pipeline developments",
            "Analyze pricing trends in target markets"
        ])
        
        return recommendations
    
    def _generate_general_insights(self) -> List[str]:
        """Generate general market insights when no specific data is found"""
        return [
            "Oncology market shows highest growth potential",
            "Generic drugs dominate in volume but not value",
            "Biologics command premium pricing",
            "Patent expiry creates market opportunities",
            "Emerging markets show increasing demand"
        ]
    
    def _generate_general_recommendations(self) -> List[str]:
        """Generate general recommendations when no specific data is found"""
        return [
            "Focus on high-value therapy areas",
            "Monitor patent expiry timelines",
            "Develop generic drug strategies",
            "Explore emerging market opportunities",
            "Invest in biologics manufacturing"
        ]
