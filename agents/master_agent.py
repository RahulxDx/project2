"""
Master Agent - Orchestrates the entire drug innovation research workflow
"""

import time
import pandas as pd
from typing import Dict, Any, List
from agents.iqvia_agent import IQVIAAgent
from agents.exim_agent import EXIMAgent
from agents.patent_agent import PatentAgent
from agents.clinical_agent import ClinicalAgent
from agents.internal_agent import InternalAgent
from agents.web_agent import WebAgent

class MasterAgent:
    """
    Master Agent that coordinates all worker agents and synthesizes results
    """
    
    def __init__(self):
        """Initialize the Master Agent and all worker agents"""
        self.worker_agents = {
            'IQVIA Insights Agent': IQVIAAgent(),
            'EXIM Trends Agent': EXIMAgent(),
            'Patent Landscape Agent': PatentAgent(),
            'Clinical Trials Agent': ClinicalAgent(),
            'Internal Knowledge Agent': InternalAgent(),
            'Web Intelligence Agent': WebAgent()
        }
        
        self.analysis_history = []
    
    def orchestrate_analysis(self, query: str, analysis_type: str = "Comprehensive Analysis") -> Dict[str, Any]:
        """
        Orchestrate the complete analysis workflow
        
        Args:
            query: The research query (molecule name, disease, etc.)
            analysis_type: Type of analysis to perform
            
        Returns:
            Dictionary containing results from all agents
        """
        print(f"Master Agent: Starting analysis for '{query}' with type '{analysis_type}'")
        
        # Determine which agents to run based on analysis type
        agents_to_run = self._select_agents_for_analysis(analysis_type)
        
        # Initialize results dictionary
        all_results = {}
        
        # Run each selected agent
        for agent_name in agents_to_run:
            if agent_name in self.worker_agents:
                try:
                    print(f"Master Agent: Running {agent_name}...")
                    agent = self.worker_agents[agent_name]
                    result = agent.analyze(query)
                    all_results[agent_name] = result
                    
                    # Add to analysis history
                    self.analysis_history.append({
                        'timestamp': time.time(),
                        'query': query,
                        'agent': agent_name,
                        'result': result
                    })
                    
                except Exception as e:
                    print(f"Master Agent: Error in {agent_name}: {str(e)}")
                    all_results[agent_name] = {
                        'summary': f"Error occurred during analysis: {str(e)}",
                        'data': None,
                        'insights': [],
                        'recommendations': []
                    }
        
        # Synthesize final results
        synthesized_summary = self._synthesize_results(query, all_results)
        all_results['Master Agent Synthesis'] = {
            'summary': synthesized_summary,
            'data': None,
            'insights': self._extract_key_insights(all_results),
            'recommendations': self._generate_recommendations(all_results)
        }
        
        return all_results
    
    def _select_agents_for_analysis(self, analysis_type: str) -> List[str]:
        """
        Select which agents to run based on analysis type
        
        Args:
            analysis_type: Type of analysis requested
            
        Returns:
            List of agent names to run
        """
        if analysis_type == "Comprehensive Analysis":
            return list(self.worker_agents.keys())
        elif analysis_type == "Patent Focus":
            return ['Patent Landscape Agent', 'Clinical Trials Agent', 'Internal Knowledge Agent']
        elif analysis_type == "Clinical Trials Focus":
            return ['Clinical Trials Agent', 'IQVIA Insights Agent', 'Internal Knowledge Agent']
        elif analysis_type == "Market Intelligence Focus":
            return ['IQVIA Insights Agent', 'EXIM Trends Agent', 'Web Intelligence Agent']
        else:
            return list(self.worker_agents.keys())
    
    def _synthesize_results(self, query: str, agent_results: Dict[str, Any]) -> str:
        """
        Synthesize results from all agents into a comprehensive summary
        
        Args:
            query: Original research query
            agent_results: Results from all worker agents
            
        Returns:
            Synthesized summary string
        """
        synthesis_parts = [
            f"Comprehensive analysis of '{query}' reveals the following key findings:"
        ]
        
        # Extract key findings from each agent
        for agent_name, results in agent_results.items():
            if isinstance(results, dict) and 'summary' in results:
                synthesis_parts.append(f"\n• {agent_name}: {results['summary']}")
        
        # Add cross-agent insights
        synthesis_parts.append("\n\nCross-Agent Insights:")
        
        # Check for patent-clinical trial correlations
        if 'Patent Landscape Agent' in agent_results and 'Clinical Trials Agent' in agent_results:
            synthesis_parts.append("• Patent landscape shows active development with ongoing clinical trials")
        
        # Check for market-clinical correlations
        if 'IQVIA Insights Agent' in agent_results and 'Clinical Trials Agent' in agent_results:
            synthesis_parts.append("• Market data aligns with clinical development pipeline")
        
        # Check for regulatory insights
        if 'Web Intelligence Agent' in agent_results:
            synthesis_parts.append("• Regulatory landscape shows active guidelines and approvals")
        
        return " ".join(synthesis_parts)
    
    def _extract_key_insights(self, agent_results: Dict[str, Any]) -> List[str]:
        """
        Extract key insights from all agent results
        
        Args:
            agent_results: Results from all worker agents
            
        Returns:
            List of key insights
        """
        insights = []
        
        for agent_name, results in agent_results.items():
            if isinstance(results, dict) and 'insights' in results:
                insights.extend(results['insights'])
        
        # Add cross-agent insights
        if len(agent_results) > 3:
            insights.append("Multiple data sources confirm strong development pipeline")
        
        if any('patent' in str(results).lower() for results in agent_results.values()):
            insights.append("Active patent portfolio indicates commercial viability")
        
        return insights[:10]  # Limit to top 10 insights
    
    def _generate_recommendations(self, agent_results: Dict[str, Any]) -> List[str]:
        """
        Generate actionable recommendations based on all agent results
        
        Args:
            agent_results: Results from all worker agents
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Extract recommendations from individual agents
        for agent_name, results in agent_results.items():
            if isinstance(results, dict) and 'recommendations' in results:
                recommendations.extend(results['recommendations'])
        
        # Add master-level recommendations
        if 'Patent Landscape Agent' in agent_results:
            recommendations.append("Monitor patent expiry dates for competitive advantage")
        
        if 'Clinical Trials Agent' in agent_results:
            recommendations.append("Track ongoing clinical trials for partnership opportunities")
        
        if 'IQVIA Insights Agent' in agent_results:
            recommendations.append("Analyze market trends for strategic positioning")
        
        recommendations.append("Conduct regular competitive intelligence updates")
        recommendations.append("Establish cross-functional research collaboration")
        
        return recommendations[:8]  # Limit to top 8 recommendations
    
    def get_analysis_history(self) -> List[Dict[str, Any]]:
        """
        Get the history of all analyses performed
        
        Returns:
            List of analysis history entries
        """
        return self.analysis_history
    
    def get_agent_status(self) -> Dict[str, str]:
        """
        Get the status of all worker agents
        
        Returns:
            Dictionary mapping agent names to their status
        """
        status = {}
        for agent_name, agent in self.worker_agents.items():
            try:
                # Simple health check - try to access agent attributes
                if hasattr(agent, 'analyze'):
                    status[agent_name] = "Ready"
                else:
                    status[agent_name] = "Error"
            except:
                status[agent_name] = "Error"
        
        return status
