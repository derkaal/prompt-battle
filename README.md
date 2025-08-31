# Prompting Framework Experiment

This project tests different prompting frameworks using either OpenAI or Mistral APIs to evaluate their effectiveness in tool calling scenarios.

## Features

- **Multi-API Support**: Works with both OpenAI and Mistral APIs
- **Modular Architecture**: Clean separation of concerns with configurable clients
- **Environment-based Configuration**: Secure API key management
- **Four Prompting Frameworks**: Tests different approaches to prompt engineering

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```bash
# For OpenAI
OPENAI_API_KEY=your_openai_api_key_here

# For Mistral
MISTRAL_API_KEY=your_mistral_api_key_here
```

## Usage

### Run with OpenAI (default)

```bash
python run_study.py
```

### Run with Mistral

```bash
python run_study.py --provider mistral
```

### Set API Keys via Environment Variables

```bash
# For OpenAI
export OPENAI_API_KEY="your_key_here"
python run_study.py --provider openai

# For Mistral
export MISTRAL_API_KEY="your_key_here"
python run_study.py --provider mistral
```

## Configuration Options

You can customize the behavior using environment variables:

### OpenAI Configuration
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Model to use (default: gpt-5-nano)
- `OPENAI_TEMPERATURE`: Temperature setting (default: 1 - required for gpt-5-nano)
- `OPENAI_MAX_TOKENS`: Maximum tokens (optional)

### Mistral Configuration
- `MISTRAL_API_KEY`: Your Mistral API key (required)
- `MISTRAL_MODEL`: Model to use (default: mistral-large-latest)
- `MISTRAL_BASE_URL`: API base URL (default: https://api.mistral.ai/v1)
- `MISTRAL_TEMPERATURE`: Temperature setting (default: 0.1)
- `MISTRAL_MAX_TOKENS`: Maximum tokens (optional)

## Project Structure

```
├── run_study.py          # Main experiment script
├── config.py             # Configuration management
├── api_clients.py        # API client abstractions
├── tools.py              # Tool schema definitions
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore           # Git ignore file (protects API keys)
└── README.md            # This file
```

## Prompting Frameworks Tested

1. **Designer's Paradigm**: Direct, function-focused approach
2. **Linguistic Imperative**: Goal and success criteria focused
3. **Managerial Directive**: SMART goals methodology
4. **Hip-Hop G-Funk Protocol**: Creative, unconventional style

## Test Cases

The experiment includes test cases of varying difficulty:

- **Easy**: Direct tool calls (weather, email)
- **Medium**: Multi-step or slightly ambiguous requests
- **Hard**: Cases where no tool call is expected

## Output

The script provides detailed results showing:
- Individual test case results
- Framework accuracy comparison
- Tool call success rates

Example output:
```
| Framework | Correct Tool Calls | Accuracy |
|---|---|---|
| Designer's Paradigm | 4/6 | 66.67% |
| Linguistic Imperative | 2/6 | 33.33% |
| Managerial Directive | 6/6 | 100.00% |
| Hip-Hop G-Funk Protocol | 5/6 | 83.33% |
```

## Error Handling

The script includes comprehensive error handling for:
- Missing API keys
- Network connectivity issues
- API rate limits
- Invalid responses

## Security

- API keys are stored in `.env` file (not tracked by git)
- `.gitignore` prevents accidental commit of sensitive data
- Use `.env.example` as template for configuration

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.