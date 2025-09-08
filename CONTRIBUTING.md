# Contributing to Python Code Agent

First off, thank you for considering contributing to Python Code Agent! It's people like you that make Python Code Agent such a great tool.

## Code of Conduct

This project and everyone participating in it is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

- Ensure the bug was not already reported by searching on GitHub under [Issues](https://github.com/yourusername/python-code-agent/issues).
- If you're unable to find an open issue addressing the problem, [open a new one](https://github.com/yourusername/python-code-agent/issues/new). Be sure to include:
  - A clear, descriptive title
  - A description of the expected behavior
  - A description of the actual behavior
  - Steps to reproduce the issue
  - Any relevant logs or screenshots

### Suggesting Enhancements

- Use GitHub Issues to submit enhancement suggestions
- Clearly describe the enhancement and why you think it would be valuable
- Include any relevant code or mockups if applicable

### Your First Code Contribution

1. Fork the repository
2. Create a new branch for your feature or bugfix:
   ```bash
   git checkout -b feature/amazing-feature
   # or
   git checkout -b bugfix/annoying-bug
   ```
3. Make your changes
4. Add tests for your changes
5. Run the test suite to ensure everything passes
6. Commit your changes with a descriptive commit message
7. Push your branch to your fork
8. Open a pull request

## Development Environment Setup

1. Fork and clone the repository
2. Set up a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install the package in development mode:
   ```bash
   pip install -e .
   ```
4. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Testing

Run the test suite with:
```bash
pytest
```

Run with coverage report:
```bash
pytest --cov=python_code_agent tests/
```

## Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use [Black](https://github.com/psf/black) for code formatting
- Run flake8 to check for style issues:
  ```bash
  flake8 python_code_agent tests
  ```
- Use type hints for all function parameters and return values
- Write docstrings for all public modules, classes, and functions following [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)

## Pull Request Process

1. Ensure any install or build dependencies are removed before the end of the layer when doing a build
2. Update the README.md with details of changes to the interface, including new environment variables, exposed ports, useful file locations, and container parameters
3. Increase the version number in setup.py and the README.md to the new version that this Pull Request would represent. The versioning scheme we use is [SemVer](http://semver.org/)
4. You may merge the Pull Request in once you have the sign-off of two other developers, or if you do not have permission to do that, you may request the second reviewer to merge it for you

## License

By contributing, you agree that your contributions will be licensed under its MIT License.
