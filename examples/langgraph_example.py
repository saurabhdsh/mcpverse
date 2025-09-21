"""
Example LangGraph project for MCPify conversion.
This demonstrates how to structure a LangGraph project with tools.
"""

from typing import Dict, Any, List
import json


def tool(name: str, description: str = ""):
    """Simple tool decorator for LangGraph compatibility."""
    def decorator(func):
        func._tool_name = name
        func._tool_description = description
        return func
    return decorator


@tool("search_web", "Search the web for information")
def search_web(query: str, max_results: int = 5) -> Dict[str, Any]:
    """
    Search the web for information about a given query.
    
    Args:
        query: The search query
        max_results: Maximum number of results to return
        
    Returns:
        Dictionary containing search results
    """
    # Mock implementation
    return {
        "query": query,
        "results": [
            {"title": f"Result {i+1}", "url": f"https://example.com/{i+1}", "snippet": f"Snippet for {query} {i+1}"}
            for i in range(min(max_results, 3))
        ],
        "total_results": min(max_results, 3)
    }


@tool("analyze_text", "Analyze text for sentiment and key topics")
def analyze_text(text: str, language: str = "en") -> Dict[str, Any]:
    """
    Analyze text for sentiment and extract key topics.
    
    Args:
        text: The text to analyze
        language: Language code for analysis
        
    Returns:
        Dictionary containing analysis results
    """
    # Mock implementation
    return {
        "text": text,
        "language": language,
        "sentiment": "positive",
        "confidence": 0.85,
        "topics": ["AI", "technology", "analysis"],
        "word_count": len(text.split())
    }


@tool("generate_summary", "Generate a summary of the given text")
def generate_summary(text: str, max_length: int = 100) -> str:
    """
    Generate a concise summary of the given text.
    
    Args:
        text: The text to summarize
        max_length: Maximum length of the summary
        
    Returns:
        Summary string
    """
    # Mock implementation
    words = text.split()
    summary = " ".join(words[:max_length//5])  # Rough word count estimation
    if len(words) > max_length//5:
        summary += "..."
    return summary


@tool("translate_text", "Translate text to another language")
def translate_text(text: str, target_language: str, source_language: str = "auto") -> Dict[str, Any]:
    """
    Translate text from one language to another.
    
    Args:
        text: The text to translate
        target_language: Target language code
        source_language: Source language code (auto-detect if not specified)
        
    Returns:
        Dictionary containing translation results
    """
    # Mock implementation
    return {
        "original_text": text,
        "translated_text": f"[{target_language}] {text}",
        "source_language": source_language,
        "target_language": target_language,
        "confidence": 0.9
    }


class LangGraphAgent:
    """Example LangGraph agent with multiple tools."""
    
    def __init__(self, name: str = "LangGraphAgent"):
        self.name = name
        self.tools = [search_web, analyze_text, generate_summary, translate_text]
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools."""
        return [
            {
                "name": tool.__name__,
                "description": getattr(tool, '_tool_description', tool.__doc__ or ""),
                "function": tool
            }
            for tool in self.tools
        ]
    
    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a tool by name."""
        for tool in self.tools:
            if tool.__name__ == tool_name:
                return tool(**kwargs)
        raise ValueError(f"Tool '{tool_name}' not found")
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process a query using available tools."""
        # Simple workflow: search -> analyze -> summarize
        search_results = search_web(query)
        
        # Analyze the first result
        if search_results["results"]:
            first_result = search_results["results"][0]
            analysis = analyze_text(first_result["snippet"])
            
            # Generate summary
            summary = generate_summary(first_result["snippet"])
            
            return {
                "query": query,
                "search_results": search_results,
                "analysis": analysis,
                "summary": summary
            }
        
        return {"query": query, "error": "No search results found"}


# Example usage
if __name__ == "__main__":
    agent = LangGraphAgent()
    
    # Test individual tools
    print("=== Testing Individual Tools ===")
    
    # Test search
    search_result = search_web("artificial intelligence", max_results=3)
    print(f"Search result: {json.dumps(search_result, indent=2)}")
    
    # Test analysis
    analysis_result = analyze_text("This is a great example of AI technology!")
    print(f"Analysis result: {json.dumps(analysis_result, indent=2)}")
    
    # Test summary
    summary = generate_summary("This is a very long text that needs to be summarized into a shorter version.")
    print(f"Summary: {summary}")
    
    # Test translation
    translation = translate_text("Hello world", "es")
    print(f"Translation: {json.dumps(translation, indent=2)}")
    
    print("\n=== Testing Agent Workflow ===")
    
    # Test agent workflow
    result = agent.process_query("machine learning applications")
    print(f"Agent result: {json.dumps(result, indent=2)}")
