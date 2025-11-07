"""
EXIM Trends Agent - Analyzes import-export data for pharmaceutical APIs and drugs
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
import os

class EXIMAgent:
    """
    Agent that analyzes import-export trends for pharmaceutical products
    """
    
    def __init__(self):
        """Initialize the EXIM Agent"""
        self.data_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'exim_data.csv')
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load EXIM data from CSV file"""
        try:
            self.data = pd.read_csv(self.data_file)
            print(f"EXIM Agent: Loaded {len(self.data)} records")
        except Exception as e:
            print(f"EXIM Agent: Error loading data: {str(e)}")
            self.data = pd.DataFrame()
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """
        Analyze import-export data for the given query
        
        Args:
            query: The research query (molecule name, country, etc.)
            
        Returns:
            Dictionary containing analysis results
        """
        print(f"EXIM Agent: Analyzing query '{query}'")
        
        if self.data.empty:
            return {
                'summary': "No import-export data available for analysis",
                'data': None,
                'insights': [],
                'recommendations': []
            }
        
        # Find relevant data based on query
        relevant_data = self._find_relevant_data(query)
        
        if relevant_data.empty:
            return {
                'summary': f"No specific import-export data found for '{query}', but general trade trends are available",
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
        
        # Search in countries
        country_matches = self.data[
            self.data['country'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Search in API types
        api_matches = self.data[
            self.data['api_type'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Combine matches
        relevant_data = pd.concat([molecule_matches, country_matches, api_matches]).drop_duplicates()
        
        return relevant_data
    
    def _generate_summary(self, query: str, data: pd.DataFrame) -> str:
        """
        Generate a summary of the import-export analysis
        
        Args:
            query: The research query
            data: Relevant data for analysis
            
        Returns:
            Summary string
        """
        if data.empty:
            return f"No specific import-export data found for '{query}'"
        
        total_import_volume = data['import_volume_kg'].sum()
        total_export_volume = data['export_volume_kg'].sum()
        total_import_value = data['import_value_million'].sum()
        total_export_value = data['export_value_million'].sum()
        
        # Calculate trade balance
        trade_balance = total_export_value - total_import_value
        
        summary_parts = [
            f"Import-Export analysis for '{query}' shows:",
            f"• Total import volume: {total_import_volume:,.0f} kg",
            f"• Total export volume: {total_export_volume:,.0f} kg",
            f"• Total import value: ${total_import_value:.1f}M",
            f"• Total export value: ${total_export_value:.1f}M",
            f"• Trade balance: ${trade_balance:+.1f}M"
        ]
        
        # Add country insights
        if len(data) > 0:
            top_import_country = data.loc[data['import_volume_kg'].idxmax(), 'country']
            top_export_country = data.loc[data['export_volume_kg'].idxmax(), 'country']
            summary_parts.extend([
                f"• Top import country: {top_import_country}",
                f"• Top export country: {top_export_country}"
            ])
        
        return " ".join(summary_parts)
    
    def _generate_insights(self, data: pd.DataFrame) -> List[str]:
        """
        Generate trade insights from the data
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of insights
        """
        insights = []
        
        if data.empty:
            return insights
        
        # Volume insights
        if len(data) > 0:
            total_import_volume = data['import_volume_kg'].sum()
            total_export_volume = data['export_volume_kg'].sum()
            if total_import_volume > total_export_volume:
                insights.append("Net importer of pharmaceutical products")
            else:
                insights.append("Net exporter of pharmaceutical products")
        
        # Value insights
        if len(data) > 0:
            total_import_value = data['import_value_million'].sum()
            total_export_value = data['export_value_million'].sum()
            avg_import_price = total_import_value / data['import_volume_kg'].sum() if data['import_volume_kg'].sum() > 0 else 0
            avg_export_price = total_export_value / data['export_volume_kg'].sum() if data['export_volume_kg'].sum() > 0 else 0
            insights.append(f"Average import price: ${avg_import_price:.2f}/kg")
            insights.append(f"Average export price: ${avg_export_price:.2f}/kg")
        
        # Country insights
        if len(data) > 0:
            unique_countries = data['country'].nunique()
            insights.append(f"Trade relationships with {unique_countries} countries")
        
        # API type insights
        if len(data) > 0:
            api_types = data['api_type'].value_counts()
            if len(api_types) > 0:
                dominant_api = api_types.index[0]
                insights.append(f"Dominant API type: {dominant_api}")
        
        # Seasonal insights
        if len(data) > 0:
            quarters = data['quarter'].value_counts()
            if len(quarters) > 0:
                peak_quarter = quarters.index[0]
                insights.append(f"Peak trading quarter: {peak_quarter}")
        
        return insights
    
    def _generate_recommendations(self, data: pd.DataFrame) -> List[str]:
        """
        Generate recommendations based on trade analysis
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if data.empty:
            return recommendations
        
        # Trade balance recommendations
        total_import_value = data['import_value_million'].sum()
        total_export_value = data['export_value_million'].sum()
        trade_balance = total_export_value - total_import_value
        
        if trade_balance < 0:
            recommendations.append("Focus on increasing export volumes to improve trade balance")
        else:
            recommendations.append("Maintain strong export position and explore new markets")
        
        # Price optimization
        if len(data) > 0:
            avg_import_price = total_import_value / data['import_volume_kg'].sum() if data['import_volume_kg'].sum() > 0 else 0
            avg_export_price = total_export_value / data['export_volume_kg'].sum() if data['export_volume_kg'].sum() > 0 else 0
            
            if avg_export_price > avg_import_price:
                recommendations.append("Export pricing is favorable - maintain premium positioning")
            else:
                recommendations.append("Review export pricing strategy for better margins")
        
        # Country diversification
        if len(data) > 0:
            country_concentration = data['country'].value_counts()
            if len(country_concentration) > 0 and country_concentration.iloc[0] > len(data) * 0.5:
                recommendations.append("Diversify trading partners to reduce concentration risk")
        
        # API type recommendations
        if len(data) > 0:
            api_types = data['api_type'].value_counts()
            if 'Biologic' in api_types.index:
                recommendations.append("Biologics show high value - consider expanding production")
            if 'Generic API' in api_types.index:
                recommendations.append("Generic APIs show volume potential - optimize manufacturing")
        
        # General recommendations
        recommendations.extend([
            "Monitor trade regulations and tariffs",
            "Establish strategic partnerships in key markets",
            "Invest in supply chain optimization",
            "Track currency fluctuations impact"
        ])
        
        return recommendations
    
    def _generate_general_insights(self) -> List[str]:
        """Generate general trade insights when no specific data is found"""
        return [
            "China and India dominate API manufacturing",
            "Biologics command premium pricing in trade",
            "Generic APIs show high volume but lower margins",
            "Trade regulations impact pharmaceutical flows",
            "Currency fluctuations affect trade competitiveness"
        ]
    
    def _generate_general_recommendations(self) -> List[str]:
        """Generate general recommendations when no specific data is found"""
        return [
            "Diversify supply chain across multiple countries",
            "Monitor trade policy changes",
            "Invest in local manufacturing capabilities",
            "Establish strategic partnerships",
            "Optimize logistics and distribution"
        ]
