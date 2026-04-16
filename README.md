# AI-Verifier

A verification and code analysis tool for the AI-TOOL project, using DeepSeek AI and other verification methods.

## Purpose

This project serves as an independent verification layer for AI-TOOL, ensuring code quality, security, and reliability before integrating changes from Claude or Codex AIs. It uses DeepSeek AI for intelligent code analysis and cross-referencing.

## Features

- **Syntax Checking**: Validates Python syntax using AST parsing
- **DeepSeek AI Analysis**: Leverages DeepSeek's advanced code understanding for:
  - Bug detection
  - Security vulnerability scanning
  - Best practices compliance
  - Performance optimization suggestions
  - Code quality assessment
- **Comprehensive Reporting**: Generates detailed Markdown reports for all analyzed files

## Installation

1. Ensure Python 3.8+ is installed
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure API key in `.env` file:
   ```
   DEEPSEEK_API_KEY=your_api_key_here
   ```

## Usage

Run the verifier:
```bash
python verifier.py
```

This will:
1. Scan all Python files in the `../AI-TOOL` directory
2. Perform syntax checks
3. Send code to DeepSeek AI for analysis
4. Generate `verification_report.md` with findings

## Future Enhancements

- Integration with Ollama for local LLM verification
- Automated testing integration
- CI/CD pipeline integration
- Multi-language support

## Dependencies

- requests: For API communication
- python-dotenv: For environment variable management
- pathlib: For file system operations (built-in)