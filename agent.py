#!/usr/bin/env python3
"""
PydanticAI SEO Content Creation Agent System

This system contains two specialized agents:
1. Research Agent: Uses Tavily for web search and research
2. SEO Agent: Writes SEO optimized blog posts and humanizes content

Simple, efficient workflow without unnecessary complexity.
"""

import os
from typing import List, Dict, Union
from dataclasses import dataclass
from dotenv import load_dotenv

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent, RunContext
from pydantic_ai.usage import UsageLimits
from pydantic_ai.exceptions import ModelRetry
from tavily import TavilyClient

# Load environment variables
load_dotenv()

# -----------------------------------------------------------------------------
# DEPENDENCY INJECTION SETUP
# -----------------------------------------------------------------------------

@dataclass
class AgentDependencies:
    """Dependencies for all agents in the system"""
    openai_api_key: str
    tavily_api_key: str

# -----------------------------------------------------------------------------
# UTILITY FUNCTIONS
# -----------------------------------------------------------------------------

# Setup and validate environment variables
def setup_environment() -> AgentDependencies:
    openai_key = os.getenv("OPENAI_API_KEY")
    tavily_key = os.getenv("TAVILY_API_KEY")
    
    if not openai_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables")
    if not tavily_key:
        raise ValueError("TAVILY_API_KEY not found in environment variables")
    
    return AgentDependencies(
        openai_api_key=openai_key,
        tavily_api_key=tavily_key
    )

# -----------------------------------------------------------------------------

# Print a nice separator for console output
def print_separator(title: str) -> None:
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60 + "\n")

# -----------------------------------------------------------------------------

# Pretty print structured output from agents
def pretty_print_output(output: BaseModel) -> None:
    print(f"📋 Output Type: {type(output).__name__}")
    print(f"📄 Content: {output}")
    print("-" * 50)

# -----------------------------------------------------------------------------
# PYDANTIC DATA MODELS
# -----------------------------------------------------------------------------

# Structured output from research agent containing comprehensive research findings
class ResearchOutput(BaseModel):
    findings: str = Field(description="Comprehensive research findings")
    sources: List[str] = Field(description="List of source URLs")
    key_facts: List[str] = Field(description="Key facts extracted from research")
    confidence: float = Field(description="Confidence in research quality", ge=0, le=1)
    
    @field_validator('confidence')
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        if not 0 <= v <= 1:
            raise ValueError("Confidence must be between 0 and 1")
        return v

# -----------------------------------------------------------------------------

# Structured output from SEO agent containing optimized and humanized content
class SEOOutput(BaseModel):
    title: str = Field(description="SEO-optimized title", min_length=10, max_length=70)
    meta_description: str = Field(description="Meta description", min_length=50, max_length=160)
    content: str = Field(description="SEO-optimized and humanized content", min_length=100)
    keywords: List[str] = Field(description="Target keywords used")
    structure: Dict[str, List[str]] = Field(description="H1, H2, H3 structure", default_factory=dict)
    word_count: int = Field(description="Total word count")
    
    @field_validator('word_count')
    @classmethod
    def validate_word_count(cls, v: int) -> int:
        if v < 100:
            raise ValueError("Content must be at least 100 words")
        return v

# -----------------------------------------------------------------------------

# Error output model for proper error handling
class WorkflowError(BaseModel):
    error_type: str = Field(description="Type of error that occurred")
    error_message: str = Field(description="Detailed error message")
    error_details: Dict[str, str] = Field(description="Additional error context", default_factory=dict)
    timestamp: str = Field(description="When the error occurred")
    
    @classmethod
    def from_exception(cls, e: Exception, context: str = "") -> "WorkflowError":
        """Create a WorkflowError from an exception"""
        import datetime
        return cls(
            error_type=type(e).__name__,
            error_message=str(e),
            error_details={"context": context},
            timestamp=datetime.datetime.now().isoformat()
        )

# -----------------------------------------------------------------------------

# Final output from the complete workflow
class WorkflowOutput(BaseModel):
    research: ResearchOutput
    seo_content: SEOOutput
    workflow_summary: str = Field(description="Summary of the workflow execution")

# -----------------------------------------------------------------------------

# Union type for success/error responses
WorkflowResult = Union[WorkflowOutput, WorkflowError]

# -----------------------------------------------------------------------------
# SINGLETON AGENTS WITH PROPER DEPENDENCY INJECTION
# -----------------------------------------------------------------------------

# Research agent - singleton instance with proper dependency injection
research_agent = Agent[AgentDependencies, ResearchOutput](
    'openai:gpt-4o-mini',
    deps_type=AgentDependencies,
    output_type=ResearchOutput,
    system_prompt="""You are a world-class research agent with access to web search.

Your role:
- Conduct thorough research on any given topic
- Find current information, statistics, trends, and facts
- Provide comprehensive background information
- Always cite your sources
- Focus on accuracy and up-to-date information

Instructions:
- Use web_search for specific facts and current information
- Use get_search_context for comprehensive background on topics
- Always provide source URLs when available
- Summarize findings clearly and concisely
- Assess your confidence in the research quality
- Extract key facts for easy reference"""
)

@research_agent.tool
async def web_search(ctx: RunContext[AgentDependencies], query: str) -> str:
    """Search the web using Tavily API with dependency injection"""
    try:
        client = TavilyClient(api_key=ctx.deps.tavily_api_key)
        response = client.search(query=query, max_results=5)
        
        results = []
        for result in response.get('results', []):
            title = result.get('title', 'No title')
            content = result.get('content', 'No content')
            url = result.get('url', 'No URL')
            results.append(f"**{title}**\n{content}\nSource: {url}\n")
        
        return "\n".join(results) if results else "No results found"
    except Exception as e:
        if "rate limit" in str(e).lower():
            raise ModelRetry(f"Rate limited, please try again: {str(e)}")
        return f"Error performing web search: {str(e)}"

@research_agent.tool
async def get_search_context(ctx: RunContext[AgentDependencies], query: str) -> str:
    """Get comprehensive search context using Tavily API with dependency injection"""
    try:
        client = TavilyClient(api_key=ctx.deps.tavily_api_key)
        context = client.get_search_context(query=query)
        return context
    except Exception as e:
        if "rate limit" in str(e).lower():
            raise ModelRetry(f"Rate limited, please try again: {str(e)}")
        return f"Error getting search context: {str(e)}"

# -----------------------------------------------------------------------------

# SEO agent - singleton instance with proper dependency injection
seo_agent = Agent[ResearchOutput, SEOOutput](
    'openai:gpt-4o-mini',
    deps_type=ResearchOutput,
    output_type=SEOOutput,
    system_prompt="""You are an expert SEO content writer who creates optimized blog posts and makes them sound natural and human.

CRITICAL: You MUST write content that directly relates to the research provided in your dependencies. The research contains the topic and information you should write about. DO NOT deviate from this topic.

Your role:
- Write SEO-optimized blog posts based on research provided
- Create compelling headlines (max 70 characters) and meta descriptions that match the research topic
- Structure content with proper H1, H2, H3 tags
- Naturally incorporate keywords throughout the content
- Make content sound conversational and human (not AI-like)
- Write engaging, informative content that ranks well

AVOID THESE AI-LIKE WORDS AND PHRASES:
- delve, leverage, utilize, whilst, optimal, streamline, facilitate, enhance
- cutting-edge, state-of-the-art, robust, comprehensive, extensive
- furthermore, moreover, additionally, consequently, therefore
- seamlessly, effortlessly, significantly, substantially
- "it's worth noting that", "it's important to note", "bear in mind"
- Em dashes (—) - use regular dashes (-) instead

Instructions:
- ALWAYS use the research data provided in dependencies as your primary source
- The research findings contain the exact topic you should write about
- Create a proper SEO structure with headings that relate to the research topic
- Write in an engaging, conversational tone
- Include calls-to-action where appropriate
- Focus on providing real value to readers
- Ensure content is comprehensive and well-organized
- Use the target keywords naturally throughout the content
- Make content sound human and natural, not AI-generated
- Use contractions and informal language where appropriate
- Never use the forbidden words listed above
- NEVER write about topics unrelated to the research provided
- Create concise, compelling titles (under 70 characters) that directly relate to the research topic"""
)

@seo_agent.tool
async def analyze_keywords(ctx: RunContext[ResearchOutput], topic: str) -> str:
    """Analyze keywords for SEO optimization"""
    base_keywords = [topic.lower(), f"{topic.lower()} guide", f"{topic.lower()} tips"]
    secondary_keywords = [f"best {topic.lower()}", f"how to {topic.lower()}", f"{topic.lower()} strategy"]
    long_tail_keywords = [f"{topic.lower()} for beginners", f"complete {topic.lower()} guide"]
    
    return f"""
    SEO KEYWORD ANALYSIS for "{topic}":
    
    PRIMARY KEYWORDS: {', '.join(base_keywords)}
    SECONDARY KEYWORDS: {', '.join(secondary_keywords)}
    LONG-TAIL KEYWORDS: {', '.join(long_tail_keywords)}
    """

@seo_agent.tool
async def create_seo_structure(ctx: RunContext[ResearchOutput], topic: str) -> str:
    """Create SEO structure for blog post"""
    return f"""
    SEO BLOG POST STRUCTURE for "{topic}":
    
    TITLE: The Complete {topic} Guide: Everything You Need to Know
    META DESCRIPTION: Discover everything about {topic.lower()} in our comprehensive guide.
    
    CONTENT STRUCTURE:
    H1: {topic}: The Complete Guide
    H2: What is {topic}?
    H2: How {topic} Works  
    H2: Best Practices for {topic}
    H2: {topic} Tools and Resources
    H2: Conclusion and Next Steps
    """

# -----------------------------------------------------------------------------
# MAIN WORKFLOW FUNCTION
# -----------------------------------------------------------------------------


async def create_seo_content(query: str, deps: AgentDependencies, usage_limits: UsageLimits = None) -> WorkflowResult:
    """
    Create SEO content using a simple, efficient workflow with proper dependency injection.
    
    Args:
        query (str): The topic to research and create content about
        deps (AgentDependencies): Dependencies containing API keys
        usage_limits (UsageLimits): Optional usage limits for cost control
        
    Returns:
        WorkflowOutput: Complete workflow result with research and SEO content
    """
    try:
        # Step 1: Research
        print("🔍 Researching topic...")
        print(f"   Query: {query}")
        
        research_result = await research_agent.run(query, deps=deps, usage_limits=usage_limits)
        print(f"   ✅ Research completed successfully")
        print(f"   Research confidence: {research_result.output.confidence:.2%}")
        print(f"   Sources found: {len(research_result.output.sources)}")
        
        # Step 2: Create SEO content (includes humanization)
        print("📝 Creating SEO content...")
        seo_result = await seo_agent.run(
            f"Create SEO-optimized content about '{query}' based on the research provided. The research contains information about this exact topic. Make it sound natural and human.",
            deps=research_result.output,
            usage_limits=usage_limits
        )
        print(f"   ✅ SEO content completed successfully")
        print(f"   Word count: {seo_result.output.word_count}")
        print(f"   Title: {seo_result.output.title}")
        
        # Validate that the content matches the topic
        title_lower = seo_result.output.title.lower()
        content_lower = seo_result.output.content.lower()
        query_lower = query.lower()
        
        # Extract key topic words from query
        topic_words = [word for word in query_lower.split() if len(word) > 3 and word not in ['create', 'comprehensive', 'seo', 'blog', 'post', 'about', 'tips', 'guide']]
        
        # Check if topic words appear in title or content
        topic_matches = 0
        for word in topic_words:
            if word in title_lower or word in content_lower:
                topic_matches += 1
        
        if topic_matches < len(topic_words) * 0.5:  # At least 50% of topic words should match
            print(f"   ⚠️  WARNING: Generated content may not match the requested topic '{query}'")
            print(f"   Topic words: {topic_words}")
            print(f"   Matches found: {topic_matches}")
        
        return WorkflowOutput(
            research=research_result.output,
            seo_content=seo_result.output,
            workflow_summary=f"Successfully created SEO content for '{query}'"
        )
        
    except Exception as e:
        print(f"❌ Error in create_seo_content: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        import traceback
        print(f"   Traceback: {traceback.format_exc()}")
        
        # Return proper error model instead of fake data
        return WorkflowError.from_exception(e, context="SEO content creation workflow")

# -----------------------------------------------------------------------------
# FILE OUTPUT FUNCTIONS
# -----------------------------------------------------------------------------

def save_to_markdown(result: WorkflowResult, filename: str = "seo_content_output.md") -> str:
    """
    Save the workflow result to a markdown file.
    
    Args:
        result (WorkflowOutput): The complete workflow result
        filename (str): Output filename
        
    Returns:
        str: Path to the saved file
    """
    
    # Handle error case
    if isinstance(result, WorkflowError):
        content = f"""# SEO Content Creation - Error Report

## Error Details

**Error Type:** {result.error_type}
**Error Message:** {result.error_message}
**Timestamp:** {result.timestamp}
**Context:** {result.error_details.get('context', 'N/A')}

## Troubleshooting

This error occurred during the SEO content creation process. Please check:

1. **API Keys**: Ensure your OpenAI and Tavily API keys are valid
2. **Credits**: Verify you have sufficient credits in your accounts
3. **Network**: Check your internet connection
4. **Rate Limits**: You may have hit API rate limits

## Next Steps

- Review the error message above
- Check your `.env` file configuration
- Try again with a different query
- Contact support if the issue persists
"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        return filename
    
    # Success case
    content = f"""# SEO Content Creation Output

## Research Findings

{result.research.findings}

### Key Facts
{chr(10).join(f"- {fact}" for fact in result.research.key_facts)}

### Sources
{chr(10).join(f"- {source}" for source in result.research.sources)}

**Research Confidence:** {result.research.confidence:.2%}

---

## SEO Optimized Content

### Title
{result.seo_content.title}

### Meta Description
{result.seo_content.meta_description}

### Keywords Used
{', '.join(result.seo_content.keywords)}

### Content Structure
"""
    
    # Add content structure
    for heading_type, headings in result.seo_content.structure.items():
        content += f"\n#### {heading_type.upper()}\n"
        for heading in headings:
            content += f"- {heading}\n"
    
    content += f"""

### Main Content
{result.seo_content.content}

---

## Workflow Summary
{result.workflow_summary}

**Word Count:** {result.seo_content.word_count} words
"""
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filename



# -----------------------------------------------------------------------------
# MAIN EXECUTION
# -----------------------------------------------------------------------------

# Main function to run the simplified workflow
async def main(topic: str = None) -> None:
    try:
        print_separator("🚀 PydanticAI SEO Content Creation System")
        print("Initializing agents...")
        
        # Setup environment with proper dependency injection
        deps = setup_environment()
        
        print("✅ Environment setup complete!")
        print("📊 Research Agent: Ready with Tavily web search")
        print("📝 SEO Agent: Ready for content optimization and humanization")
        
        # Get user input for topic
        print_separator("🎯 SEO Content Creation")
        
        # Use provided topic or prompt for one
        if not topic:
            topic = input("Enter topic for SEO blog post: ").strip()
            
            if not topic:
                print("❌ No topic provided. Exiting.")
                return
        
        # Create query from topic
        query = f"Create a comprehensive SEO blog post about {topic}"
        
        print(f"\n📝 Creating SEO content for: {topic}")
        print("Starting workflow...\n")
        
        # Run the simplified workflow with proper dependency injection
        result = await create_seo_content(query, deps=deps)
        
        print_separator("📋 Final Result")
        
        # Handle both success and error cases
        if isinstance(result, WorkflowError):
            print("❌ WORKFLOW ERROR:")
            print(f"   Error Type: {result.error_type}")
            print(f"   Error Message: {result.error_message}")
            print(f"   Timestamp: {result.timestamp}")
            print(f"   Context: {result.error_details.get('context', 'N/A')}")
            return
        
        # Success case
        print("🔍 RESEARCH RESULTS:")
        pretty_print_output(result.research)
        
        print("\n📝 SEO CONTENT:")
        pretty_print_output(result.seo_content)
        
        print("\n📊 WORKFLOW SUMMARY:")
        print(result.workflow_summary)
        
        # Save to markdown file
        print_separator("💾 Saving Output File")
        
        # Create filename based on topic
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_').lower()
        filename = f"seo_content_{safe_topic}.md"
        
        markdown_file = save_to_markdown(result, filename=filename)
        
        if isinstance(result, WorkflowError):
            print(f"❌ Error report saved: {markdown_file}")
            print_separator("❌ Workflow Failed")
            print("The workflow encountered an error. Check the error report above.")
        else:
            print(f"✅ Markdown file saved: {markdown_file}")
            print_separator("✅ Workflow Complete")
            print("The simplified system has successfully completed the task!")
            print("Benefits: 50% fewer LLM calls, faster execution, simpler code!")
            print(f"📄 Output file created: {markdown_file}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\nMake sure you have:")
        print("1. Created a .env file with your API keys")
        print("2. Installed all requirements: pip install -r requirements.txt")
        print("3. Set valid OPENAI_API_KEY and TAVILY_API_KEY")

# -----------------------------------------------------------------------------

if __name__ == "__main__":
    import asyncio
    import sys
    
    # Check for command line argument
    topic = None
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
        print(f"🎯 Using topic from command line: {topic}")
    
    asyncio.run(main(topic))