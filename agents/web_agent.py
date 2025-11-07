"""
Web Intelligence Agent - Analyzes external web sources for guidelines and news
"""

import requests
from bs4 import BeautifulSoup
import time
import random
from typing import Dict, Any, List
import re

class WebAgent:
    """
    Agent that analyzes external web sources for pharmaceutical guidelines and news
    """
    
    def __init__(self):
        """Initialize the Web Agent"""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.mock_data = self._generate_mock_data()
    
    def _generate_mock_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Generate mock web intelligence data"""
        return {
            'guidelines': [
                {
                    'title': 'WHO Guidelines for Antiviral Treatment',
                    'source': 'World Health Organization',
                    'url': 'https://www.who.int/guidelines/antiviral-treatment',
                    'content': 'WHO recommends early treatment with antiviral medications for severe cases. Remdesivir shows efficacy in reducing recovery time.',
                    'date': '2024-01-15',
                    'relevance_score': 0.95
                },
                {
                    'title': 'FDA Guidance on Oncology Drug Development',
                    'source': 'US Food and Drug Administration',
                    'url': 'https://www.fda.gov/guidance/oncology-drug-development',
                    'content': 'FDA provides updated guidance on clinical trial design for oncology drugs, emphasizing biomarker-driven approaches.',
                    'date': '2024-01-20',
                    'relevance_score': 0.88
                },
                {
                    'title': 'EMA Guidelines for Biologic Manufacturing',
                    'source': 'European Medicines Agency',
                    'url': 'https://www.ema.europa.eu/guidelines/biologic-manufacturing',
                    'content': 'EMA updates guidelines for biologic drug manufacturing, focusing on quality control and biosimilar development.',
                    'date': '2024-01-25',
                    'relevance_score': 0.82
                }
            ],
            'news': [
                {
                    'title': 'Breakthrough in COVID-19 Treatment Research',
                    'source': 'Pharmaceutical News',
                    'url': 'https://www.pharma-news.com/covid19-breakthrough',
                    'content': 'New research shows promising results for antiviral treatments in COVID-19 patients, with Remdesivir leading the pack.',
                    'date': '2024-02-01',
                    'relevance_score': 0.92
                },
                {
                    'title': 'Oncology Market Shows Strong Growth',
                    'source': 'Medical News Today',
                    'url': 'https://www.medicalnewstoday.com/oncology-growth',
                    'content': 'The oncology market continues to grow with immunotherapy drugs like Pembrolizumab driving significant revenue.',
                    'date': '2024-02-05',
                    'relevance_score': 0.85
                },
                {
                    'title': 'Patent Expiry Creates Generic Opportunities',
                    'source': 'Generic Drug News',
                    'url': 'https://www.generic-drug-news.com/patent-expiry',
                    'content': 'Several high-value drugs are going off-patent, creating opportunities for generic manufacturers.',
                    'date': '2024-02-10',
                    'relevance_score': 0.78
                }
            ],
            'regulatory_updates': [
                {
                    'title': 'FDA Approves New Indication for Pembrolizumab',
                    'source': 'FDA News',
                    'url': 'https://www.fda.gov/news/pembrolizumab-approval',
                    'content': 'FDA approves Pembrolizumab for additional cancer indications, expanding market opportunities.',
                    'date': '2024-02-15',
                    'relevance_score': 0.90
                },
                {
                    'title': 'EMA Fast-Track Review for Antiviral Drugs',
                    'source': 'EMA News',
                    'url': 'https://www.ema.europa.eu/news/fast-track-antiviral',
                    'content': 'EMA implements fast-track review process for promising antiviral drug candidates.',
                    'date': '2024-02-20',
                    'relevance_score': 0.87
                }
            ]
        }
    
    def analyze(self, query: str) -> Dict[str, Any]:
        """
        Analyze web sources for the given query
        
        Args:
            query: The research query (molecule name, topic, etc.)
            
        Returns:
            Dictionary containing analysis results
        """
        print(f"Web Agent: Analyzing query '{query}'")
        
        # Simulate web scraping delay
        time.sleep(random.uniform(1, 3))
        
        # Find relevant web content
        relevant_content = self._find_relevant_content(query)
        
        if not relevant_content:
            return {
                'summary': f"No specific web content found for '{query}', but general pharmaceutical news is available",
                'data': self._get_general_content(),
                'insights': self._generate_general_insights(),
                'recommendations': self._generate_general_recommendations()
            }
        
        # Generate analysis
        summary = self._generate_summary(query, relevant_content)
        insights = self._generate_insights(relevant_content)
        recommendations = self._generate_recommendations(relevant_content)
        
        return {
            'summary': summary,
            'data': relevant_content,
            'insights': insights,
            'recommendations': recommendations
        }
    
    def _find_relevant_content(self, query: str) -> List[Dict[str, Any]]:
        """
        Find web content relevant to the query
        
        Args:
            query: The research query
            
        Returns:
            List of relevant content
        """
        query_lower = query.lower()
        relevant_content = []
        
        # Search in guidelines
        for guideline in self.mock_data['guidelines']:
            if self._is_content_relevant(guideline, query_lower):
                relevant_content.append({
                    'type': 'Guideline',
                    'title': guideline['title'],
                    'source': guideline['source'],
                    'content': guideline['content'],
                    'url': guideline['url'],
                    'date': guideline['date'],
                    'relevance_score': guideline['relevance_score']
                })
        
        # Search in news
        for news in self.mock_data['news']:
            if self._is_content_relevant(news, query_lower):
                relevant_content.append({
                    'type': 'News',
                    'title': news['title'],
                    'source': news['source'],
                    'content': news['content'],
                    'url': news['url'],
                    'date': news['date'],
                    'relevance_score': news['relevance_score']
                })
        
        # Search in regulatory updates
        for update in self.mock_data['regulatory_updates']:
            if self._is_content_relevant(update, query_lower):
                relevant_content.append({
                    'type': 'Regulatory Update',
                    'title': update['title'],
                    'source': update['source'],
                    'content': update['content'],
                    'url': update['url'],
                    'date': update['date'],
                    'relevance_score': update['relevance_score']
                })
        
        # Sort by relevance score
        relevant_content.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return relevant_content[:10]  # Return top 10 most relevant
    
    def _is_content_relevant(self, content: Dict[str, Any], query_lower: str) -> bool:
        """
        Check if content is relevant to the query
        
        Args:
            content: Content to check
            query_lower: Lowercase query string
            
        Returns:
            True if content is relevant
        """
        # Check in title
        if query_lower in content['title'].lower():
            return True
        
        # Check in content
        if query_lower in content['content'].lower():
            return True
        
        # Check for common pharmaceutical terms
        pharma_terms = ['drug', 'medicine', 'pharmaceutical', 'therapy', 'treatment', 'clinical', 'trial']
        if any(term in query_lower for term in pharma_terms):
            return True
        
        return False
    
    def _generate_summary(self, query: str, content: List[Dict[str, Any]]) -> str:
        """
        Generate a summary of the web intelligence analysis
        
        Args:
            query: The research query
            content: Relevant content
            
        Returns:
            Summary string
        """
        if not content:
            return f"No specific web content found for '{query}'"
        
        total_content = len(content)
        content_types = {}
        for item in content:
            content_type = item['type']
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        type_summary = ", ".join([f"{content_type}: {count}" for content_type, count in content_types.items()])
        
        # Calculate average relevance score
        avg_relevance = sum(item['relevance_score'] for item in content) / len(content)
        
        summary_parts = [
            f"Web intelligence analysis for '{query}' found:",
            f"• Total sources: {total_content}",
            f"• Content types: {type_summary}",
            f"• Average relevance: {avg_relevance:.2f}"
        ]
        
        # Add key insights
        if content:
            top_source = content[0]
            summary_parts.append(f"• Top source: {top_source['title']} ({top_source['source']})")
        
        return " ".join(summary_parts)
    
    def _generate_insights(self, content: List[Dict[str, Any]]) -> List[str]:
        """
        Generate insights from the web content
        
        Args:
            content: Relevant content
            
        Returns:
            List of insights
        """
        insights = []
        
        if not content:
            return insights
        
        # Content type insights
        content_types = {}
        for item in content:
            content_type = item['type']
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        if 'Guideline' in content_types:
            insights.append(f"{content_types['Guideline']} regulatory guidelines available")
        
        if 'News' in content_types:
            insights.append(f"{content_types['News']} recent news articles found")
        
        if 'Regulatory Update' in content_types:
            insights.append(f"{content_types['Regulatory Update']} regulatory updates tracked")
        
        # Source insights
        sources = set(item['source'] for item in content)
        insights.append(f"Information from {len(sources)} different sources")
        
        # Relevance insights
        high_relevance = [item for item in content if item['relevance_score'] > 0.9]
        if high_relevance:
            insights.append(f"{len(high_relevance)} highly relevant sources identified")
        
        # Content insights
        if content:
            # Check for regulatory mentions
            regulatory_mentions = sum(1 for item in content if 'fda' in item['content'].lower() or 'ema' in item['content'].lower())
            if regulatory_mentions > 0:
                insights.append(f"{regulatory_mentions} sources mention regulatory agencies")
            
            # Check for market mentions
            market_mentions = sum(1 for item in content if 'market' in item['content'].lower() or 'revenue' in item['content'].lower())
            if market_mentions > 0:
                insights.append(f"{market_mentions} sources discuss market trends")
        
        return insights
    
    def _generate_recommendations(self, content: List[Dict[str, Any]]) -> List[str]:
        """
        Generate recommendations based on web intelligence analysis
        
        Args:
            content: Relevant content
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if not content:
            return recommendations
        
        # Content type recommendations
        content_types = {}
        for item in content:
            content_type = item['type']
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        if 'Guideline' in content_types:
            recommendations.append("Review regulatory guidelines for compliance requirements")
        
        if 'News' in content_types:
            recommendations.append("Monitor industry news for market trends and opportunities")
        
        if 'Regulatory Update' in content_types:
            recommendations.append("Stay updated on regulatory changes and approvals")
        
        # Source recommendations
        sources = set(item['source'] for item in content)
        if len(sources) > 1:
            recommendations.append("Cross-reference information from multiple sources")
        
        # Relevance recommendations
        high_relevance = [item for item in content if item['relevance_score'] > 0.9]
        if high_relevance:
            recommendations.append("Prioritize highly relevant sources for decision making")
        
        # Content-based recommendations
        if content:
            # Check for regulatory mentions
            regulatory_mentions = sum(1 for item in content if 'fda' in item['content'].lower() or 'ema' in item['content'].lower())
            if regulatory_mentions > 0:
                recommendations.append("Monitor regulatory agency communications")
            
            # Check for market mentions
            market_mentions = sum(1 for item in content if 'market' in item['content'].lower() or 'revenue' in item['content'].lower())
            if market_mentions > 0:
                recommendations.append("Analyze market trends for strategic planning")
        
        # General recommendations
        recommendations.extend([
            "Regularly monitor web sources for updates",
            "Verify information from multiple sources",
            "Track regulatory and market developments",
            "Use web intelligence for competitive analysis"
        ])
        
        return recommendations
    
    def _get_general_content(self) -> List[Dict[str, Any]]:
        """Get general content when no specific matches are found"""
        general_content = []
        
        # Add top guidelines
        for guideline in self.mock_data['guidelines'][:2]:
            general_content.append({
                'type': 'Guideline',
                'title': guideline['title'],
                'source': guideline['source'],
                'content': guideline['content'][:200] + "...",
                'url': guideline['url'],
                'date': guideline['date']
            })
        
        # Add top news
        for news in self.mock_data['news'][:2]:
            general_content.append({
                'type': 'News',
                'title': news['title'],
                'source': news['source'],
                'content': news['content'][:200] + "...",
                'url': news['url'],
                'date': news['date']
            })
        
        return general_content
    
    def _generate_general_insights(self) -> List[str]:
        """Generate general insights when no specific data is found"""
        return [
            "Regulatory guidelines provide compliance requirements",
            "Industry news tracks market trends and developments",
            "Regulatory updates indicate approval timelines",
            "Multiple sources provide comprehensive coverage",
            "Web intelligence supports strategic decision making"
        ]
    
    def _generate_general_recommendations(self) -> List[str]:
        """Generate general recommendations when no specific data is found"""
        return [
            "Monitor regulatory agency websites regularly",
            "Track industry news and market developments",
            "Verify information from multiple sources",
            "Use web intelligence for competitive analysis",
            "Stay updated on regulatory changes and approvals"
        ]

