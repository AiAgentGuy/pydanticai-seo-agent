# PydanticAI SEO Content Creation Agent

A streamlined, type-safe SEO content creation system built with PydanticAI. This system uses two specialized agents to research topics and create SEO-optimized, human-sounding blog posts.

## 🚀 Features

This system contains two specialized agents with proper dependency injection:

1. **Research Agent** 🔍
   - Uses Tavily API for real-time web search
   - Gathers current information, statistics, and trends
   - Provides comprehensive research with source citations
   - Returns structured research findings with confidence scores

2. **SEO Agent** 📝
   - Creates SEO-optimized blog posts based on research
   - Performs keyword analysis and optimization
   - Structures content with proper H1, H2, H3 tags
   - Makes content sound natural and human (removes AI patterns)
   - Writes engaging, authoritative content that ranks well

## 🛠️ Setup

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone https://github.com/AiAgentGuy/pydanticai-seo-agent.git
cd pydanticai-seo-agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
# Copy the environment template
cp env_template.txt .env

# Edit .env and add your API keys
nano .env
```

Add your API keys:
```env
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### 3. Get API Keys

- **OpenAI API Key**: Get from [OpenAI Platform](https://platform.openai.com/api-keys)
- **Tavily API Key**: Get from [Tavily](https://tavily.com) (free tier available)

### 4. Run the System

```bash
# Activate virtual environment
source venv/bin/activate

# Run with a specific topic
python agent.py "sustainable living tips"

# Or run interactively
python agent.py
```

## 🎯 Usage

The system follows a simple, efficient workflow:

1. **Research Phase**: Agent researches your topic using Tavily web search
2. **SEO Content Creation**: Agent writes optimized blog post with proper structure and humanization

### Command Line Usage

```bash
# Create content about a specific topic
python agent.py "digital marketing strategies"

# Create content about another topic
python agent.py "healthy meal prep for busy professionals"
```

### Interactive Usage

```bash
python agent.py
# Then enter your topic when prompted
```

## 🔧 Technical Details

- **Framework**: PydanticAI with type-safe agents
- **LLM**: OpenAI GPT-4o-mini
- **Web Search**: Tavily API
- **Python Version**: 3.9+
- **Architecture**: Simple two-agent workflow with dependency injection

## 📋 AI Pattern Removal

The SEO agent automatically removes these AI-like patterns:

### Forbidden Words:
- delve, leverage, utilize, whilst, optimal, streamline
- facilitate, enhance, cutting-edge, state-of-the-art
- robust, comprehensive, extensive, furthermore, moreover
- seamlessly, effortlessly, significantly, substantially

### Forbidden Phrases:
- "it's worth noting that"
- "it's important to note"
- "bear in mind"
- Em dashes (—) - replaced with regular dashes (-)

## 🚀 Example Output

The system produces:
1. **Research findings** with sources and confidence scores
2. **SEO-optimized blog post** with:
   - Compelling title (under 70 characters)
   - Meta description (50-160 characters)
   - Structured content with H1, H2, H3 headings
   - Keyword analysis and optimization
   - Natural, human-sounding content
   - Word count and quality validation

## 📁 Project Structure

```
pydanticai-seo-agent/
├── agent.py              # Main PydanticAI agent system
├── requirements.txt      # Python dependencies
├── env_template.txt     # Environment template
├── .env                 # Your API keys (create this)
└── README.md           # This file
```

## 🔍 Key Benefits

- **Type Safety**: Full Pydantic validation for inputs and outputs
- **Dependency Injection**: Clean separation of concerns
- **Error Handling**: Proper error models and retry logic
- **Usage Limits**: Built-in cost control with usage limits
- **Simple Architecture**: No complex orchestration, just two focused agents
- **Fast Execution**: 50% fewer LLM calls compared to complex systems

## 🔍 Troubleshooting

1. **Import Errors**: Make sure virtual environment is activated
2. **API Errors**: Check your API keys in .env file
3. **Rate Limits**: System includes automatic retry logic for rate limits
4. **Network Issues**: Ensure internet connection for Tavily searches

## 📝 License

This project is open source. Feel free to modify and adapt for your needs.