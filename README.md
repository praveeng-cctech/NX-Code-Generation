# NX Code Generator

A Python LangGraph-based tool for generating C# NX Open API validation code from natural language design rules.

## Overview

This tool uses a multi-agent LangGraph architecture (inspired by Open SWE) to automatically generate C# validation code that can be run inside Siemens NX software. Simply provide your design validation rules in plain English, and the tool will generate production-ready C# code.

## Architecture

The system consists of four LangGraph agents:

1. **Manager** - Routes validation requests and initializes the workflow
2. **Planner** - Analyzes rules and creates a code generation strategy
3. **Programmer** - Generates C# NX Open API code based on the plan
4. **Reviewer** - Reviews generated code for correctness and quality

## Installation

### Prerequisites

- Python 3.11 or higher
- Poetry (recommended) or pip
- OpenAI API key

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd nx-code-generator
```

2. Install dependencies using Poetry:
```bash
poetry install
```

Or using pip:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

## Usage

### Option 1: FastAPI Service

Start the API server:

```bash
cd apps/api/src
python main.py
```

The API will be available at `http://localhost:8000`

#### API Endpoints

**Upload rules file and generate code:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@examples/sample_rules.txt"
```

**Generate code from text:**
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "rules_text": "All holes must have a minimum diameter of 5mm\nAll edges must have fillets"
  }'
```

**Check job status:**
```bash
curl "http://localhost:8000/status/{job_id}"
```

**Download generated code:**
```bash
curl "http://localhost:8000/code/{job_id}" -o Validator.cs
```

### Option 2: LangGraph Studio

1. Install LangGraph CLI:
```bash
pip install langgraph-cli
```

2. Start LangGraph Studio:
```bash
langgraph dev
```

3. Open LangGraph Studio in your browser to visualize and debug the graphs

### Option 3: Direct Python Usage

```python
from agent.graphs.manager.graph import graph as manager_graph
from agent.graphs.planner.graph import graph as planner_graph
from agent.graphs.programmer.graph import graph as programmer_graph
from agent.graphs.reviewer.graph import graph as reviewer_graph

# Load your rules
with open("examples/sample_rules.txt", "r") as f:
    rules_text = f.read()

# Run Manager
manager_result = await manager_graph.ainvoke({
    "messages": [],
    "rules_text": rules_text,
    "rules": [],
    "error": None,
    "request_type": "generate_code",
    "job_id": "test-001"
})

# Run Planner
planner_result = await planner_graph.ainvoke({
    "messages": manager_result["messages"],
    "rules_text": rules_text,
    "rules": manager_result["rules"],
    "error": None,
    "plan": None,
    "plan_approved": False,
})

# Run Programmer
programmer_result = await programmer_graph.ainvoke({
    "messages": planner_result["messages"],
    "rules_text": rules_text,
    "rules": manager_result["rules"],
    "error": None,
    "plan": planner_result["plan"],
    "generated_code": None,
    "iteration": 0,
    "max_iterations": 3,
})

# Run Reviewer
reviewer_result = await reviewer_graph.ainvoke({
    "messages": programmer_result["messages"],
    "rules_text": rules_text,
    "rules": manager_result["rules"],
    "error": None,
    "generated_code": programmer_result["generated_code"],
    "review_feedback": None,
    "approved": False,
})

# Get generated code
generated_code = programmer_result["generated_code"].code
print(generated_code)
```

## Writing Validation Rules

Create a text file with your validation rules in natural language. Each rule should be on its own line.

Example (`rules.txt`):
```
All holes must have a minimum diameter of 5mm
All edges must have a fillet radius of at least 2mm
Material density must be specified and greater than 0
Wall thickness must be at least 3mm for all solid bodies
All features must have unique names
```

See `examples/sample_rules.txt` for more comprehensive examples.

## Using Generated Code in Siemens NX

1. Generate the C# code using this tool
2. Open Siemens NX
3. Go to **Tools → Journal → Play**
4. Select the generated `.cs` file
5. Click **Run** to execute the validation

The validation results will be displayed in NX or saved to a report file (depending on the generated code).

## Project Structure

```
nx-code-generator/
├── apps/
│   ├── agent/          # LangGraph agents
│   │   └── src/
│   │       ├── graphs/      # Manager, Planner, Programmer, Reviewer
│   │       ├── tools/       # Utility tools
│   │       └── utils/       # Helper functions
│   └── api/            # FastAPI service
│       └── src/
│           └── main.py
├── packages/
│   └── shared/         # Shared types and utilities
│       └── src/
│           └── types.py
├── examples/
│   └── sample_rules.txt
├── langgraph.json      # LangGraph configuration
├── pyproject.toml      # Poetry configuration
└── README.md
```

## Development

### Running Tests

```bash
poetry run pytest
```

### Code Formatting

```bash
poetry run black .
poetry run ruff check .
```

### Type Checking

```bash
poetry run mypy .
```

## Configuration

Edit `langgraph.json` to configure:
- Python version
- Graph entry points
- Dependencies
- Environment file location

## LLM Models

By default, the tool uses GPT-4o via OpenAI API. You can modify the model in the graph nodes:

```python
llm = ChatOpenAI(model="gpt-4o", temperature=0)
```

To use different OpenAI models:

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4-turbo", temperature=0)  # or "gpt-3.5-turbo"
```

## Troubleshooting

**Import Errors:**
- Ensure you're running from the project root
- Check that all packages are installed: `poetry install`

**API Key Errors:**
- Verify your `.env` file has `OPENAI_API_KEY` set
- Check the key is valid and has sufficient credits

**Generated Code Issues:**
- Review the code review feedback in the API response
- Try providing more detailed/specific rules
- Check the LangSmith trace for debugging (if enabled)

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

This project is inspired by the [Open SWE](https://github.com/langchain-ai/open-swe) architecture and uses:
- [LangGraph](https://github.com/langchain-ai/langgraph) for agent orchestration
- [LangChain](https://github.com/langchain-ai/langchain) for LLM interactions
- [FastAPI](https://fastapi.tiangolo.com/) for the REST API
- [OpenAI GPT-4](https://openai.com/) for code generation and analysis
