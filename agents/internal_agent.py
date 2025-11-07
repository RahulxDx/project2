"""
Internal Knowledge Agent - Analyzes internal research documents and knowledge base
"""

import json
import pandas as pd
from typing import Dict, Any, List
import os

class InternalAgent:
    """
    Agent that analyzes internal research documents and knowledge base
    """
    
    def __init__(self):
        """Initialize the Internal Agent"""
        self.data_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'internal_docs.json')
        self.data = None
        self._load_data()
    
    def _load_data(self):
        """Load internal documents from JSON file"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            print(f"Internal Agent: Loaded internal documents")
        except Exception as e:
            print(f"Internal Agent: Error loading data: {str(e)}")
            self.data = {}
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """
        Analyze internal documents for the given query
        
        Args:
            query: The research query (molecule name, topic, etc.)
            
        Returns:
            Dictionary containing analysis results
        """
        print(f"Internal Agent: Analyzing query '{query}'")
        
        if not self.data:
            return {
                'summary': "No internal documents available for analysis",
                'data': None,
                'insights': [],
                'recommendations': []
            }
        
        # Find relevant documents based on query
        relevant_docs = self._find_relevant_documents(query)
        
        if not relevant_docs:
            return {
                'summary': f"No specific internal documents found for '{query}', but general knowledge base is available",
                'data': self._get_general_documents(),
                'insights': self._generate_general_insights(),
                'recommendations': self._generate_general_recommendations()
            }
        
        # Generate analysis
        summary = self._generate_summary(query, relevant_docs)
        insights = self._generate_insights(relevant_docs)
        recommendations = self._generate_recommendations(relevant_docs)
        
        return {
            'summary': summary,
            'data': relevant_docs,
            'insights': insights,
            'recommendations': recommendations
        }
    
    def _find_relevant_documents(self, query: str) -> List[Dict[str, Any]]:
        """
        Find documents relevant to the query
        
        Args:
            query: The research query
            
        Returns:
            List of relevant documents
        """
        query_lower = query.lower()
        relevant_docs = []
        
        # Search in research notes
        if 'research_notes' in self.data:
            for doc in self.data['research_notes']:
                if self._is_document_relevant(doc, query_lower):
                    relevant_docs.append({
                        'type': 'Research Note',
                        'title': doc['title'],
                        'content': doc['content'],
                        'author': doc['author'],
                        'date': doc['date'],
                        'tags': doc['tags']
                    })
        
        # Search in competitive intelligence
        if 'competitive_intelligence' in self.data:
            for doc in self.data['competitive_intelligence']:
                if self._is_document_relevant(doc, query_lower):
                    relevant_docs.append({
                        'type': 'Competitive Intelligence',
                        'title': doc['title'],
                        'content': doc['content'],
                        'company': doc['company'],
                        'date': doc['date']
                    })
        
        # Search in regulatory updates
        if 'regulatory_updates' in self.data:
            for doc in self.data['regulatory_updates']:
                if self._is_document_relevant(doc, query_lower):
                    relevant_docs.append({
                        'type': 'Regulatory Update',
                        'title': doc['title'],
                        'content': doc['content'],
                        'agency': doc['agency'],
                        'date': doc['date']
                    })
        
        # Search in market forecasts
        if 'market_forecasts' in self.data:
            for doc in self.data['market_forecasts']:
                if self._is_document_relevant(doc, query_lower):
                    relevant_docs.append({
                        'type': 'Market Forecast',
                        'title': doc['title'],
                        'content': doc['content'],
                        'therapy_area': doc['therapy_area'],
                        'cagr': doc['cagr'],
                        'date': doc['forecast_period']
                    })
        
        return relevant_docs
    
    def _is_document_relevant(self, doc: Dict[str, Any], query_lower: str) -> bool:
        """
        Check if a document is relevant to the query
        
        Args:
            doc: Document to check
            query_lower: Lowercase query string
            
        Returns:
            True if document is relevant
        """
        # Check in title
        if 'title' in doc and query_lower in doc['title'].lower():
            return True
        
        # Check in content
        if 'content' in doc and query_lower in doc['content'].lower():
            return True
        
        # Check in molecules list
        if 'molecules' in doc:
            for molecule in doc['molecules']:
                if query_lower in molecule.lower():
                    return True
        
        # Check in tags
        if 'tags' in doc:
            for tag in doc['tags']:
                if query_lower in tag.lower():
                    return True
        
        # Check in company name
        if 'company' in doc and query_lower in doc['company'].lower():
            return True
        
        # Check in therapy area
        if 'therapy_area' in doc and query_lower in doc['therapy_area'].lower():
            return True
        
        return False
    
    def _generate_summary(self, query: str, docs: List[Dict[str, Any]]) -> str:
        """
        Generate a summary of the internal document analysis
        
        Args:
            query: The research query
            docs: Relevant documents
            
        Returns:
            Summary string
        """
        if not docs:
            return f"No specific internal documents found for '{query}'"
        
        total_docs = len(docs)
        doc_types = {}
        for doc in docs:
            doc_type = doc['type']
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
        
        type_summary = ", ".join([f"{doc_type}: {count}" for doc_type, count in doc_types.items()])
        
        summary_parts = [
            f"Internal knowledge analysis for '{query}' found:",
            f"• Total documents: {total_docs}",
            f"• Document types: {type_summary}"
        ]
        
        # Add key insights from documents
        if docs:
            # Get most recent document
            recent_doc = max(docs, key=lambda x: x.get('date', ''))
            summary_parts.append(f"• Most recent: {recent_doc['title']} ({recent_doc['date']})")
        
        return " ".join(summary_parts)
    
    def _generate_insights(self, docs: List[Dict[str, Any]]) -> List[str]:
        """
        Generate insights from the internal documents
        
        Args:
            docs: Relevant documents
            
        Returns:
            List of insights
        """
        insights = []
        
        if not docs:
            return insights
        
        # Document type insights
        doc_types = {}
        for doc in docs:
            doc_type = doc['type']
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
        
        if 'Research Note' in doc_types:
            insights.append(f"{doc_types['Research Note']} research notes provide internal expertise")
        
        if 'Competitive Intelligence' in doc_types:
            insights.append(f"{doc_types['Competitive Intelligence']} competitive intelligence reports available")
        
        if 'Regulatory Update' in doc_types:
            insights.append(f"{doc_types['Regulatory Update']} regulatory updates tracked")
        
        if 'Market Forecast' in doc_types:
            insights.append(f"{doc_types['Market Forecast']} market forecasts available")
        
        # Content insights
        if docs:
            # Check for market size mentions
            market_mentions = sum(1 for doc in docs if 'billion' in doc['content'].lower() or 'million' in doc['content'].lower())
            if market_mentions > 0:
                insights.append(f"{market_mentions} documents contain market size data")
            
            # Check for patent mentions
            patent_mentions = sum(1 for doc in docs if 'patent' in doc['content'].lower())
            if patent_mentions > 0:
                insights.append(f"{patent_mentions} documents discuss patent landscape")
            
            # Check for clinical trial mentions
            trial_mentions = sum(1 for doc in docs if 'clinical' in doc['content'].lower() or 'trial' in doc['content'].lower())
            if trial_mentions > 0:
                insights.append(f"{trial_mentions} documents reference clinical trials")
        
        return insights
    
    def _generate_recommendations(self, docs: List[Dict[str, Any]]) -> List[str]:
        """
        Generate recommendations based on internal document analysis
        
        Args:
            docs: Relevant documents
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if not docs:
            return recommendations
        
        # Document type recommendations
        doc_types = {}
        for doc in docs:
            doc_type = doc['type']
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
        
        if 'Research Note' in doc_types:
            recommendations.append("Review internal research notes for expert insights")
        
        if 'Competitive Intelligence' in doc_types:
            recommendations.append("Monitor competitive intelligence for market positioning")
        
        if 'Regulatory Update' in doc_types:
            recommendations.append("Stay updated on regulatory changes and guidelines")
        
        if 'Market Forecast' in doc_types:
            recommendations.append("Use market forecasts for strategic planning")
        
        # Content-based recommendations
        if docs:
            # Check for market opportunity mentions
            opportunity_mentions = sum(1 for doc in docs if 'opportunity' in doc['content'].lower())
            if opportunity_mentions > 0:
                recommendations.append("Explore market opportunities identified in internal documents")
            
            # Check for risk mentions
            risk_mentions = sum(1 for doc in docs if 'risk' in doc['content'].lower() or 'challenge' in doc['content'].lower())
            if risk_mentions > 0:
                recommendations.append("Address risks and challenges identified in internal analysis")
            
            # Check for partnership mentions
            partnership_mentions = sum(1 for doc in docs if 'partnership' in doc['content'].lower() or 'collaboration' in doc['content'].lower())
            if partnership_mentions > 0:
                recommendations.append("Consider partnership opportunities mentioned in internal documents")
        
        # General recommendations
        recommendations.extend([
            "Regularly update internal knowledge base",
            "Cross-reference internal insights with external data",
            "Share findings with relevant stakeholders",
            "Document new insights for future reference"
        ])
        
        return recommendations
    
    def _get_general_documents(self) -> List[Dict[str, Any]]:
        """Get a sample of general documents when no specific matches are found"""
        general_docs = []
        
        if 'research_notes' in self.data and self.data['research_notes']:
            general_docs.append({
                'type': 'Research Note',
                'title': self.data['research_notes'][0]['title'],
                'content': self.data['research_notes'][0]['content'][:200] + "...",
                'author': self.data['research_notes'][0]['author'],
                'date': self.data['research_notes'][0]['date']
            })
        
        if 'competitive_intelligence' in self.data and self.data['competitive_intelligence']:
            general_docs.append({
                'type': 'Competitive Intelligence',
                'title': self.data['competitive_intelligence'][0]['title'],
                'content': self.data['competitive_intelligence'][0]['content'][:200] + "...",
                'company': self.data['competitive_intelligence'][0]['company'],
                'date': self.data['competitive_intelligence'][0]['date']
            })
        
        return general_docs
    
    def _generate_general_insights(self) -> List[str]:
        """Generate general insights when no specific data is found"""
        return [
            "Internal knowledge base contains research notes and competitive intelligence",
            "Regular updates on regulatory changes and market trends",
            "Expert insights from internal research teams",
            "Competitive analysis and market positioning data",
            "Strategic recommendations based on internal expertise"
        ]
    
    def _generate_general_recommendations(self) -> List[str]:
        """Generate general recommendations when no specific data is found"""
        return [
            "Review internal research notes for expert insights",
            "Monitor competitive intelligence updates",
            "Stay informed about regulatory changes",
            "Use internal market forecasts for planning",
            "Leverage internal expertise for strategic decisions"
        ]
