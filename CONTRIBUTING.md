# Contributing to Stock Agent

Thank you for your interest in contributing to Stock Agent! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Development Workflow](#development-workflow)
- [Code Style](#code-style)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)
- [Reporting Issues](#reporting-issues)

## Code of Conduct

This project follows a code of conduct to ensure a welcoming environment for all contributors. By participating, you agree to:

- Be respectful and inclusive
- Focus on constructive feedback
- Accept responsibility for mistakes
- Show empathy towards other contributors
- Help create a positive community

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/stock-agent.git
   cd stock-agent
   ```
3. Set up the development environment (see below)
4. Create a feature branch for your changes

## Development Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git

### Installation

1. Install development dependencies:
   ```bash
   make dev-install
   # or
   pip install -e ".[dev,test]"
   ```

2. Set up pre-commit hooks:
   ```bash
   make install-pre-commit
   # or
   pre-commit install
   ```

3. Copy environment configuration:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

4. Initialize the database (if needed):
   ```bash
   make init-db
   ```

## Development Workflow

1. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes following the code style guidelines

3. Run tests and linting:
   ```bash
   make test
   make lint
   make type-check
   ```

4. Format your code:
   ```bash
   make format
   ```

5. Run pre-commit checks:
   ```bash
   make pre-commit
   ```

6. Commit your changes:
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

7. Push to your fork and create a pull request

## Code Style

This project uses several tools to maintain code quality:

### Black (Code Formatting)
- Line length: 88 characters
- Target Python versions: 3.8+
- Run with: `make format` or `black src tests`

### isort (Import Sorting)
- Profile: black
- Run with: `make format` or `isort src tests`

### Ruff (Linting)
- Comprehensive Python linter
- Run with: `make lint` or `ruff check src tests`

### MyPy (Type Checking)
- Strict type checking enabled
- Run with: `make type-check` or `mypy src`

### Commit Messages

Follow conventional commit format:
- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `style:` - Code style changes
- `refactor:` - Code refactoring
- `test:` - Test additions/changes
- `chore:` - Maintenance tasks

Examples:
```
feat: add new technical indicator for RSI calculation
fix: resolve memory leak in data fetcher
docs: update API documentation for trading endpoints
```

## Testing

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run unit tests only
make test-unit

# Run integration tests only
make test-integration
```

### Writing Tests

- Use pytest framework
- Place test files in `tests/` directory
- Name test files as `test_*.py`
- Use descriptive test function names
- Include docstrings for complex tests
- Mock external dependencies (APIs, databases)

Example test structure:
```python
import pytest
from stock_agent.analysis.technical_analysis import TechnicalAnalysis

class TestTechnicalAnalysis:
    def test_calculate_sma(self):
        ta = TechnicalAnalysis()
        prices = [100, 101, 102, 103, 104]
        result = ta.calculate_sma(prices, period=3)
        expected = [101.0, 102.0, 103.0]  # Last 3 values
        assert result == expected
```

## Documentation

### Code Documentation

- Use docstrings for all public functions, classes, and modules
- Follow Google docstring format
- Include type hints where possible
- Document parameters, return values, and exceptions

### Project Documentation

- Update README.md for significant changes
- Add API documentation in `docs/api_reference.md`
- Update architecture documentation in `docs/architecture.md`

### Building Documentation

```bash
make docs
make serve-docs  # For local development
```

## Submitting Changes

### Pull Request Process

1. Ensure all tests pass
2. Update documentation if needed
3. Add tests for new features
4. Ensure code follows style guidelines
5. Write a clear PR description including:
   - What changes were made
   - Why the changes were needed
   - How to test the changes
   - Any breaking changes

### Review Process

- All PRs require review before merging
- Address review feedback promptly
- Keep PRs focused on a single feature/fix
- Squash commits when appropriate

## Reporting Issues

### Bug Reports

When reporting bugs, please include:

- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- Environment details (Python version, OS, etc.)
- Relevant log output
- Screenshots if applicable

### Feature Requests

For feature requests, please include:

- Clear description of the proposed feature
- Use case and benefits
- Implementation suggestions (optional)
- Mockups or examples (if applicable)

## Additional Resources

- [Project Architecture](docs/architecture.md)
- [API Reference](docs/api_reference.md)
- [User Guide](docs/user_guide.md)
- [Development Notes](docs/development.md)

Thank you for contributing to Stock Agent! 🚀
