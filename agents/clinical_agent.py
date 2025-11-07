"""
Clinical Trials Agent - Analyzes clinical trial data for molecules and indications
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
import os
from datetime import datetime, timedelta

class ClinicalAgent:
    """
    Agent that analyzes clinical trial data for pharmaceutical molecules
    """
    
    def __init__(self):
        """Initialize the Clinical Agent"""
        self.data_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'clinical_trials.csv')
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load clinical trial data from CSV file"""
        try:
            self.data = pd.read_csv(self.data_file)
            # Convert date columns to datetime
            self.data['start_date'] = pd.to_datetime(self.data['start_date'])
            self.data['end_date'] = pd.to_datetime(self.data['end_date'])
            print(f"Clinical Agent: Loaded {len(self.data)} records")
        except Exception as e:
            print(f"Clinical Agent: Error loading data: {str(e)}")
            self.data = pd.DataFrame()
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """
        Analyze clinical trial data for the given query
        
        Args:
            query: The research query (molecule name, indication, etc.)
            
        Returns:
            Dictionary containing analysis results
        """
        print(f"Clinical Agent: Analyzing query '{query}'")
        
        if self.data.empty:
            return {
                'summary': "No clinical trial data available for analysis",
                'data': None,
                'insights': [],
                'recommendations': []
            }
        
        # Find relevant data based on query
        relevant_data = self._find_relevant_data(query)
        
        if relevant_data.empty:
            return {
                'summary': f"No specific clinical trial data found for '{query}', but general trial landscape is available",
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
        
        # Search in indications
        indication_matches = self.data[
            self.data['indication'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Search in sponsors
        sponsor_matches = self.data[
            self.data['sponsor'].str.lower().str.contains(query_lower, na=False)
        ]
        
        # Combine matches
        relevant_data = pd.concat([molecule_matches, indication_matches, sponsor_matches]).drop_duplicates()
        
        return relevant_data
    
    def _generate_summary(self, query: str, data: pd.DataFrame) -> str:
        """
        Generate a summary of the clinical trial analysis
        
        Args:
            query: The research query
            data: Relevant data for analysis
            
        Returns:
            Summary string
        """
        if data.empty:
            return f"No specific clinical trial data found for '{query}'"
        
        total_trials = len(data)
        active_trials = len(data[data['status'] == 'Active'])
        completed_trials = len(data[data['status'] == 'Completed'])
        
        # Phase distribution
        phase_counts = data['phase'].value_counts()
        phase_summary = ", ".join([f"{phase}: {count}" for phase, count in phase_counts.items()])
        
        # Total participants
        total_participants = data['participants'].sum()
        
        # Success rate
        positive_results = len(data[data['results'] == 'Positive'])
        success_rate = (positive_results / len(data)) * 100 if len(data) > 0 else 0
        
        summary_parts = [
            f"Clinical trial analysis for '{query}' shows:",
            f"• Total trials: {total_trials}",
            f"• Active trials: {active_trials}",
            f"• Completed trials: {completed_trials}",
            f"• Phase distribution: {phase_summary}",
            f"• Total participants: {total_participants:,}",
            f"• Success rate: {success_rate:.1f}%"
        ]
        
        # Add indication insights
        if len(data) > 0:
            top_indication = data['indication'].value_counts().index[0]
            summary_parts.append(f"• Top indication: {top_indication}")
        
        return " ".join(summary_parts)
    
    def _generate_insights(self, data: pd.DataFrame) -> List[str]:
        """
        Generate clinical trial insights from the data
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of insights
        """
        insights = []
        
        if data.empty:
            return insights
        
        # Trial status insights
        if len(data) > 0:
            status_counts = data['status'].value_counts()
            if 'Active' in status_counts.index:
                insights.append(f"{status_counts['Active']} active trials indicate ongoing development")
            if 'Completed' in status_counts.index:
                insights.append(f"{status_counts['Completed']} completed trials provide efficacy data")
        
        # Phase insights
        if len(data) > 0:
            phase_counts = data['phase'].value_counts()
            if 'Phase 3' in phase_counts.index:
                insights.append(f"{phase_counts['Phase 3']} Phase 3 trials indicate advanced development")
            if 'Phase 4' in phase_counts.index:
                insights.append(f"{phase_counts['Phase 4']} Phase 4 trials show post-marketing studies")
        
        # Results insights
        if len(data) > 0:
            result_counts = data['results'].value_counts()
            if 'Positive' in result_counts.index:
                insights.append(f"{result_counts['Positive']} trials with positive results")
            if 'Interim Positive' in result_counts.index:
                insights.append(f"{result_counts['Interim Positive']} trials with interim positive results")
        
        # Participant insights
        if len(data) > 0:
            avg_participants = data['participants'].mean()
            max_participants = data['participants'].max()
            insights.append(f"Average trial size: {avg_participants:.0f} participants")
            insights.append(f"Largest trial: {max_participants:,} participants")
        
        # Indication insights
        if len(data) > 0:
            unique_indications = data['indication'].nunique()
            insights.append(f"Trials across {unique_indications} different indications")
        
        # Sponsor insights
        if len(data) > 0:
            sponsor_counts = data['sponsor'].value_counts()
            if len(sponsor_counts) > 0:
                top_sponsor = sponsor_counts.index[0]
                insights.append(f"Leading sponsor: {top_sponsor}")
        
        # Timeline insights
        if len(data) > 0:
            current_date = datetime.now()
            recent_trials = data[data['start_date'] >= current_date - timedelta(days=365*2)]
            if len(recent_trials) > 0:
                insights.append(f"{len(recent_trials)} trials started in last 2 years")
        
        return insights
    
    def _generate_recommendations(self, data: pd.DataFrame) -> List[str]:
        """
        Generate recommendations based on clinical trial analysis
        
        Args:
            data: Relevant data for analysis
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if data.empty:
            return recommendations
        
        # Phase recommendations
        if len(data) > 0:
            phase_counts = data['phase'].value_counts()
            if 'Phase 3' in phase_counts.index and phase_counts['Phase 3'] > 0:
                recommendations.append("Monitor Phase 3 trials for regulatory approval timeline")
            if 'Phase 4' in phase_counts.index and phase_counts['Phase 4'] > 0:
                recommendations.append("Review Phase 4 data for real-world evidence")
        
        # Results recommendations
        if len(data) > 0:
            positive_trials = data[data['results'] == 'Positive']
            if len(positive_trials) > 0:
                recommendations.append("Positive trial results support market entry strategy")
            
            interim_trials = data[data['results'] == 'Interim Positive']
            if len(interim_trials) > 0:
                recommendations.append("Monitor interim results for early market signals")
        
        # Indication recommendations
        if len(data) > 0:
            indication_counts = data['indication'].value_counts()
            if len(indication_counts) > 1:
                recommendations.append("Multiple indications provide market expansion opportunities")
        
        # Sponsor recommendations
        if len(data) > 0:
            sponsor_counts = data['sponsor'].value_counts()
            if len(sponsor_counts) > 1:
                recommendations.append("Multiple sponsors indicate competitive development")
        
        # Timeline recommendations
        if len(data) > 0:
            current_date = datetime.now()
            upcoming_trials = data[data['end_date'] >= current_date]
            if len(upcoming_trials) > 0:
                recommendations.append("Monitor upcoming trial completions for new data")
        
        # General recommendations
        recommendations.extend([
            "Conduct competitive intelligence on ongoing trials",
            "Evaluate partnership opportunities with trial sponsors",
            "Monitor regulatory submissions and approvals",
            "Assess market entry timing based on trial completion",
            "Review trial design for competitive advantage"
        ])
        
        return recommendations
    
    def _generate_general_insights(self) -> List[str]:
        """Generate general clinical trial insights when no specific data is found"""
        return [
            "Phase 3 trials are critical for regulatory approval",
            "Large participant numbers indicate significant market potential",
            "Positive results drive market entry decisions",
            "Multiple indications expand market opportunities",
            "Active trials indicate ongoing development investment"
        ]
    
    def _generate_general_recommendations(self) -> List[str]:
        """Generate general recommendations when no specific data is found"""
        return [
            "Monitor clinical trial databases regularly",
            "Evaluate competitive trial landscape",
            "Assess partnership opportunities",
            "Track regulatory approval timelines",
            "Review trial design and endpoints"
        ]
