# AI Investment Evaluator

A conversational AI system that evaluates investment projects using natural language input. The system leverages CrewAI for multi-agent orchestration, Ollama for local LLM inference, and Gradio for the user interface. Investment decisions are based on NPV (Net Present Value) and IRR (Internal Rate of Return) calculations.

## Features

- **Natural Language Processing**: Describe investment projects in plain English
- **Financial Analysis**: Automatic NPV and IRR calculations using proven financial formulas
- **AI-Powered Extraction**: CrewAI agents extract financial parameters from project descriptions
- **Local LLM**: Uses Ollama with gemma3n:e2b model for secure, local processing
- **Web Interface**: Clean, intuitive Gradio interface for easy interaction
- **Investment Recommendations**: Clear APPROVE/REJECT decisions with detailed reasoning

## Prerequisites

- Python 3.8 or higher (Python 3.12 recommended)
- Ollama installed and running
- The `gemma3n:e2b` model available in Ollama

## Installation

### 1. Clone or Download the Project

```bash
# If using git
git clone <repository-url>
cd ai-investment-evaluator

# Or download and extract the project files
```

### 2. Set Up Python Virtual Environment

```bash
# Create virtual environment named "projecteval"
python3.12 -m venv projecteval

# Activate the virtual environment
# On Linux/macOS:
source projecteval/bin/activate

# On Windows:
projecteval\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt

# Or install manually:
pip install crewai langchain_ollama scipy matplotlib gradio
```

### 4. Set Up Ollama

```bash
# Install Ollama (if not already installed)
# Visit: https://ollama.ai/download

# Pull the required model
ollama pull gemma3n:e2b

# Start Ollama (if not running)
ollama serve
```

## Configuration

### Discount Rate Configuration

The system uses a default discount rate of 10% for NPV calculations. You can customize this in several ways:

#### Option 1: Environment Variable
```bash
# Set discount rate to 12% (0.12)
export DISCOUNT_RATE=0.12

# Run the application
python main.py
```

#### Option 2: Gradio Interface
- Use the "Discount Rate (%)" input field in the web interface
- Enter the rate as a percentage (e.g., 12 for 12%)
- This overrides the default/environment setting for that evaluation

#### Option 3: Modify Default in Code
Edit `models.py` and change the `DEFAULT_DISCOUNT_RATE` value:
```python
DEFAULT_DISCOUNT_RATE = 0.12  # 12%
```

## Usage

### Starting the Application

```bash
# Activate virtual environment
source projecteval/bin/activate

# Start the application
python main.py
```

The application will:
1. Check all dependencies and connections
2. Verify Ollama is running with the required model
3. Launch the web interface at http://127.0.0.1:7860

### Command Line Options

```bash
python main.py --help

# Custom host and port
python main.py --host 0.0.0.0 --port 8080

# Enable public sharing (creates public URL)
python main.py --share

# Enable debug mode
python main.py --debug
```

### Using the Web Interface

1. **Open your browser** to http://127.0.0.1:7860
2. **Enter project description** in natural language
3. **Set discount rate** (optional, defaults to 10%)
4. **Click "Evaluate Project"**
5. **Review results** including NPV, IRR, and recommendation

## Example Project Descriptions

### Example 1: Simple Manufacturing Project
```
Manufacturing Equipment Project needs $250,000 upfront investment.
Expected returns: Year 1: $75,000, Year 2: $85,000, Year 3: $95,000, Year 4: $80,000.
```

### Example 2: Software Development
```
Software Development Project requires an initial investment of $100,000.
It will generate cash flows of $30,000 in year 1, $40,000 in year 2,
$50,000 in year 3, and $35,000 in year 4.
```

### Example 3: Solar Panel Installation
```
Solar Panel Installation Project requires $50,000 initial investment.
Expected cash flows: Year 1: $15,000, Year 2: $18,000, Year 3: $20,000, Year 4: $22,000.
```

### Example 4: Equipment Upgrade
```
Equipment Upgrade costs $120,000 initially.
Expected benefits: Year 1: $40,000, Year 2: $45,000, Year 3: $50,000, Year 4: $30,000.
```

## Understanding the Results

### NPV (Net Present Value)
- **NPV > 0**: Project is profitable and should be approved
- **NPV ≤ 0**: Project will lose money and should be rejected
- **Higher NPV**: More profitable project

### IRR (Internal Rate of Return)
- **IRR > Discount Rate**: Project exceeds minimum return requirements
- **IRR ≤ Discount Rate**: Project doesn't meet minimum return requirements
- **Higher IRR**: Better return on investment

### Investment Decision
- **APPROVE**: NPV is positive, project creates value
- **REJECT**: NPV is negative or zero, project destroys value

## Project Structure

```
ai-investment-evaluator/
├── main.py                 # Main application entry point
├── agents.py              # CrewAI agents (Information Extractor, Evaluator, Decision Maker)
├── tools.py               # CrewAI tools for NPV/IRR calculations
├── models.py              # Data models and configuration
├── gradio_interface.py    # Gradio web interface
├── projecteval.py         # Core NPV/IRR calculation functions
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── tests/                # Unit and integration tests
    ├── test_agents.py
    ├── test_tools.py
    ├── test_models.py
    ├── test_gradio_interface.py
    ├── test_integration_demo.py
    └── test_workflow.py
```

## Troubleshooting

### Common Issues

#### 1. Ollama Connection Failed
```
❌ Ollama connection failed: Connection refused
```
**Solution**: 
- Ensure Ollama is installed and running: `ollama serve`
- Check if the model is available: `ollama list`
- Pull the model if missing: `ollama pull gemma3n:e2b`

#### 2. Model Not Found
```
❌ Ollama connection failed: model 'gemma3n:e2b' not found
```
**Solution**: 
```bash
ollama pull gemma3n:e2b
```

#### 3. Missing Dependencies
```
❌ crewai is not installed
```
**Solution**: 
```bash
pip install -r requirements.txt
```

#### 4. Virtual Environment Issues
```
⚠️ Not running in virtual environment
```
**Solution**: 
```bash
source projecteval/bin/activate  # Linux/macOS
# or
projecteval\Scripts\activate     # Windows
```

#### 5. Port Already in Use
```
❌ Failed to launch application: Port 7860 is already in use
```
**Solution**: 
```bash
python main.py --port 8080
```

### Getting Help

If you encounter issues:

1. **Check the logs**: The application provides detailed logging
2. **Verify prerequisites**: Ensure Python 3.8+, Ollama, and the model are available
3. **Check virtual environment**: Make sure you're in the correct environment
4. **Review error messages**: The application provides specific error guidance

## Development

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test files
python -m pytest test_agents.py
python -m pytest test_tools.py

# Run with verbose output
python -m pytest -v
```

### Code Structure

The application follows a modular architecture:

- **agents.py**: CrewAI agents for information extraction, evaluation, and decision making
- **tools.py**: CrewAI tools that wrap the core financial calculation functions
- **models.py**: Data models and configuration management
- **gradio_interface.py**: Web interface components and user interaction
- **main.py**: Application initialization, dependency checking, and startup

## License

This project is provided as-is for educational and evaluation purposes.

## Contributing

This is a demonstration project. For production use, consider:

- Enhanced error handling and validation
- Additional financial metrics (payback period, profitability index)
- Multi-project comparison features
- Database integration for project history
- Advanced visualization and reporting