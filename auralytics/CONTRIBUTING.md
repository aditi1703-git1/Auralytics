# Contributing to Auralytics

Thank you for your interest in contributing to Auralytics! This document provides guidelines for contributing to the project.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected behavior
- Actual behavior
- System information (OS, Python version, etc.)
- Relevant logs or error messages

### Suggesting Enhancements

Enhancement suggestions are welcome! Please open an issue with:
- A clear, descriptive title
- Detailed description of the proposed feature
- Use cases and benefits
- Any relevant examples or mockups

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/auralytics.git
   cd auralytics
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the code style guidelines
   - Add tests for new features
   - Update documentation as needed

4. **Test your changes**
   ```bash
   python test_meta_layers.py
   python -m pytest  # If pytest is installed
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: Brief description of your changes"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a Pull Request**
   - Provide a clear description of the changes
   - Reference any related issues
   - Ensure all tests pass

## 📝 Code Style Guidelines

### Python Code Style

- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and concise
- Use type hints where appropriate

Example:
```python
def analyze_audio(audio_path: str, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze audio file for tampering and speaker verification.
    
    Args:
        audio_path: Path to the audio file
        config: Configuration dictionary
        
    Returns:
        Dictionary containing analysis results
    """
    # Implementation here
    pass
```

### Documentation

- Update README.md for user-facing changes
- Update relevant documentation files
- Add inline comments for complex logic
- Keep documentation clear and concise

### Commit Messages

Use clear, descriptive commit messages:
- `Add: New feature description`
- `Fix: Bug fix description`
- `Update: Changes to existing feature`
- `Docs: Documentation updates`
- `Test: Test additions or modifications`
- `Refactor: Code refactoring`

## 🧪 Testing

- Add tests for new features
- Ensure existing tests pass
- Test on multiple Python versions if possible
- Test with different audio formats

## 📋 Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/auralytics.git
   cd auralytics
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install development dependencies** (optional)
   ```bash
   pip install pytest black flake8
   ```

## 🎯 Areas for Contribution

We welcome contributions in these areas:

### High Priority
- Additional ML models for tampering detection
- Support for more audio formats
- Performance optimizations
- Additional language support for transcription
- Mobile app development

### Medium Priority
- Additional visualization types
- Enhanced reporting features
- Database integration for case management
- API development for external integrations

### Documentation
- Tutorial videos
- Use case examples
- Translation to other languages
- API documentation

## 🔍 Code Review Process

1. All pull requests will be reviewed by maintainers
2. Feedback will be provided within 3-5 business days
3. Changes may be requested before merging
4. Once approved, changes will be merged to main branch

## 📜 License

By contributing to Auralytics, you agree that your contributions will be licensed under the MIT License.

## 💬 Questions?

If you have questions about contributing:
- Open an issue with the "question" label
- Check existing documentation
- Review closed issues for similar questions

## 🙏 Thank You!

Your contributions help make Auralytics better for everyone. We appreciate your time and effort!

---

**Happy Contributing! 🎉**

