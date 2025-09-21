"""
Example CrewAI project for MCPify conversion.
This demonstrates how to structure a CrewAI project with agents and tasks.
"""

from typing import Dict, Any, List, Optional
import json


def agent(name: str, role: str, goal: str, backstory: str = ""):
    """Simple agent decorator for CrewAI compatibility."""
    def decorator(func):
        func._agent_name = name
        func._agent_role = role
        func._agent_goal = goal
        func._agent_backstory = backstory
        return func
    return decorator


def task(description: str, expected_output: str = ""):
    """Simple task decorator for CrewAI compatibility."""
    def decorator(func):
        func._task_description = description
        func._task_expected_output = expected_output
        return func
    return decorator


@agent("researcher", "Research Specialist", "Conduct thorough research on given topics")
def research_agent(topic: str, depth: str = "basic") -> Dict[str, Any]:
    """
    Research agent that conducts research on a given topic.
    
    Args:
        topic: The topic to research
        depth: Research depth (basic, intermediate, advanced)
        
    Returns:
        Dictionary containing research results
    """
    # Mock implementation
    research_data = {
        "topic": topic,
        "depth": depth,
        "sources": [
            {"title": f"Research Paper on {topic}", "url": f"https://research.com/{topic}", "relevance": 0.9},
            {"title": f"Industry Report: {topic}", "url": f"https://industry.com/{topic}", "relevance": 0.8},
            {"title": f"News Article: {topic}", "url": f"https://news.com/{topic}", "relevance": 0.7}
        ],
        "key_findings": [
            f"Key finding 1 about {topic}",
            f"Key finding 2 about {topic}",
            f"Key finding 3 about {topic}"
        ],
        "confidence_score": 0.85
    }
    
    return research_data


@agent("analyst", "Data Analyst", "Analyze data and provide insights")
def analysis_agent(data: Dict[str, Any], analysis_type: str = "comprehensive") -> Dict[str, Any]:
    """
    Analysis agent that analyzes provided data.
    
    Args:
        data: The data to analyze
        analysis_type: Type of analysis to perform
        
    Returns:
        Dictionary containing analysis results
    """
    # Mock implementation
    analysis_result = {
        "data_source": data.get("topic", "unknown"),
        "analysis_type": analysis_type,
        "insights": [
            f"Insight 1 from {analysis_type} analysis",
            f"Insight 2 from {analysis_type} analysis",
            f"Insight 3 from {analysis_type} analysis"
        ],
        "metrics": {
            "data_quality": 0.9,
            "completeness": 0.8,
            "reliability": 0.85
        },
        "recommendations": [
            f"Recommendation 1 based on {analysis_type} analysis",
            f"Recommendation 2 based on {analysis_type} analysis"
        ]
    }
    
    return analysis_result


@agent("writer", "Content Writer", "Create compelling content based on research and analysis")
def writing_agent(content_brief: Dict[str, Any], style: str = "professional") -> Dict[str, Any]:
    """
    Writing agent that creates content based on research and analysis.
    
    Args:
        content_brief: Brief containing research and analysis data
        style: Writing style (professional, casual, technical)
        
    Returns:
        Dictionary containing written content
    """
    # Mock implementation
    content = {
        "style": style,
        "title": f"Comprehensive Report: {content_brief.get('topic', 'Unknown Topic')}",
        "introduction": f"This report provides a {style} analysis of {content_brief.get('topic', 'the topic')}.",
        "body": f"Based on our research and analysis, we have identified several key insights...",
        "conclusion": f"In conclusion, our {style} analysis reveals important findings...",
        "word_count": 500,
        "readability_score": 0.8
    }
    
    return content


@task("Research Task", "Comprehensive research report on the given topic")
def research_task(topic: str, requirements: Dict[str, Any]) -> Dict[str, Any]:
    """
    Research task that coordinates research activities.
    
    Args:
        topic: The topic to research
        requirements: Research requirements
        
    Returns:
        Dictionary containing research task results
    """
    # Execute research
    research_result = research_agent(topic, requirements.get("depth", "basic"))
    
    # Analyze the research
    analysis_result = analysis_agent(research_result, requirements.get("analysis_type", "comprehensive"))
    
    return {
        "task_type": "research",
        "topic": topic,
        "research": research_result,
        "analysis": analysis_result,
        "status": "completed"
    }


@task("Content Creation Task", "High-quality content based on research and analysis")
def content_creation_task(research_data: Dict[str, Any], content_requirements: Dict[str, Any]) -> Dict[str, Any]:
    """
    Content creation task that produces written content.
    
    Args:
        research_data: Research data to base content on
        content_requirements: Requirements for the content
        
    Returns:
        Dictionary containing content creation results
    """
    # Create content brief
    content_brief = {
        "topic": research_data.get("topic", "Unknown"),
        "research": research_data.get("research", {}),
        "analysis": research_data.get("analysis", {})
    }
    
    # Generate content
    content = writing_agent(content_brief, content_requirements.get("style", "professional"))
    
    return {
        "task_type": "content_creation",
        "content": content,
        "status": "completed"
    }


class CrewAICrew:
    """Example CrewAI crew with multiple agents and tasks."""
    
    def __init__(self, name: str = "ResearchCrew"):
        self.name = name
        self.agents = [research_agent, analysis_agent, writing_agent]
        self.tasks = [research_task, content_creation_task]
    
    def get_available_agents(self) -> List[Dict[str, Any]]:
        """Get list of available agents."""
        return [
            {
                "name": getattr(agent, '_agent_name', agent.__name__),
                "role": getattr(agent, '_agent_role', 'Unknown'),
                "goal": getattr(agent, '_agent_goal', ''),
                "backstory": getattr(agent, '_agent_backstory', ''),
                "function": agent
            }
            for agent in self.agents
        ]
    
    def get_available_tasks(self) -> List[Dict[str, Any]]:
        """Get list of available tasks."""
        return [
            {
                "name": task.__name__,
                "description": getattr(task, '_task_description', ''),
                "expected_output": getattr(task, '_task_expected_output', ''),
                "function": task
            }
            for task in self.tasks
        ]
    
    async def execute_agent(self, agent_name: str, **kwargs) -> Any:
        """Execute an agent by name."""
        for agent in self.agents:
            if getattr(agent, '_agent_name', agent.__name__) == agent_name:
                return agent(**kwargs)
        raise ValueError(f"Agent '{agent_name}' not found")
    
    async def execute_task(self, task_name: str, **kwargs) -> Any:
        """Execute a task by name."""
        for task in self.tasks:
            if task.__name__ == task_name:
                return task(**kwargs)
        raise ValueError(f"Task '{task_name}' not found")
    
    def run_research_workflow(self, topic: str, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Run a complete research workflow."""
        # Step 1: Research
        research_result = research_task(topic, requirements)
        
        # Step 2: Content creation
        content_result = content_creation_task(research_result, requirements.get("content_requirements", {}))
        
        return {
            "workflow": "research_and_content",
            "topic": topic,
            "research": research_result,
            "content": content_result,
            "status": "completed"
        }


# Example usage
if __name__ == "__main__":
    crew = CrewAICrew()
    
    print("=== Testing Individual Agents ===")
    
    # Test research agent
    research_result = research_agent("artificial intelligence", "advanced")
    print(f"Research result: {json.dumps(research_result, indent=2)}")
    
    # Test analysis agent
    analysis_result = analysis_agent(research_result, "comprehensive")
    print(f"Analysis result: {json.dumps(analysis_result, indent=2)}")
    
    # Test writing agent
    content_brief = {"topic": "AI", "research": research_result, "analysis": analysis_result}
    content_result = writing_agent(content_brief, "technical")
    print(f"Content result: {json.dumps(content_result, indent=2)}")
    
    print("\n=== Testing Tasks ===")
    
    # Test research task
    research_task_result = research_task("machine learning", {"depth": "intermediate", "analysis_type": "comprehensive"})
    print(f"Research task result: {json.dumps(research_task_result, indent=2)}")
    
    print("\n=== Testing Complete Workflow ===")
    
    # Test complete workflow
    workflow_result = crew.run_research_workflow(
        "blockchain technology",
        {
            "depth": "advanced",
            "analysis_type": "comprehensive",
            "content_requirements": {"style": "professional"}
        }
    )
    print(f"Workflow result: {json.dumps(workflow_result, indent=2)}")
