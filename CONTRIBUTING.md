# 🤝 Contributing to Telegram to Instagram Video Processor

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Code Style](#code-style)
- [Reporting Issues](#reporting-issues)

## 📜 Code of Conduct

This project follows a simple code of conduct:
- Be respectful and inclusive
- Focus on constructive feedback
- Help maintain a welcoming environment for all contributors

## 🚀 Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/DiplomacyDigests.git
   cd DiplomacyDigests
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/DiplomacyDigests.git
   ```

## 💻 Development Setup

### Prerequisites
- Python 3.11+
- FFmpeg installed
- Docker (optional, for containerized development)

### Local Setup
1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If it exists
   ```

3. **Copy environment file**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Validate setup**:
   ```bash
   python scripts/validate_config.py
   ```

### Development with Docker
```bash
docker-compose -f docker-compose.dev.yml up
```

## 🔧 Making Changes

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the project structure:
   ```
   app/
   ├── core/           # Configuration and logging
   ├── models/         # Pydantic data models
   ├── routers/        # FastAPI route handlers
   ├── services/       # Business logic services
   └── utils/          # Utilities and helpers
   ```

3. **Follow coding standards**:
   - Use type hints
   - Add docstrings for functions and classes
   - Follow existing code patterns
   - Keep functions focused and small

4. **Update documentation** if needed:
   - Update README.md for user-facing changes
   - Update DEPLOYMENT.md for infrastructure changes
   - Add docstrings for new functions

## 🧪 Testing

### Configuration Validation
```bash
python scripts/validate_config.py
```

### Code Linting
```bash
# Install development tools
pip install black flake8 mypy

# Format code
black app/

# Lint code
flake8 app/

# Type checking
mypy app/
```

### Manual Testing
1. **Start the service**:
   ```bash
   python -m uvicorn app.main:app --reload
   ```

2. **Test endpoints**:
   ```bash
   curl http://localhost:8000/health/
   curl http://localhost:8000/health/readiness
   ```

3. **Test with Telegram bot** (if configured)

## 📤 Submitting Changes

1. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add new feature description"
   ```

2. **Use conventional commit messages**:
   - `feat:` for new features
   - `fix:` for bug fixes
   - `docs:` for documentation changes
   - `style:` for formatting changes
   - `refactor:` for code refactoring
   - `test:` for adding tests
   - `chore:` for maintenance tasks

3. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

4. **Create a Pull Request**:
   - Go to GitHub and create a PR from your branch
   - Provide a clear title and description
   - Reference any related issues
   - Wait for review

## 🎨 Code Style

### Python Style Guide
- Follow PEP 8
- Use Black for code formatting
- Maximum line length: 88 characters
- Use type hints for function parameters and return values

### Example Function
```python
async def process_video(
    self, 
    video_path: str, 
    background_path: str
) -> Optional[str]:
    """
    Process video with background overlay.
    
    Args:
        video_path: Path to input video file
        background_path: Path to background image
        
    Returns:
        Path to processed video or None if failed
        
    Raises:
        FFmpegProcessingException: If video processing fails
    """
    try:
        # Implementation here
        return processed_path
    except Exception as e:
        self.logger.error(f"Video processing failed: {e}")
        raise FFmpegProcessingException(str(e))
```

### Async/Await Guidelines
- Use `async/await` for I/O operations
- Use `asyncio.gather()` for parallel operations
- Handle exceptions in async contexts properly

### Error Handling
- Use custom exception classes from `app.utils.exceptions`
- Log errors with appropriate context
- Provide user-friendly error messages

## 🐛 Reporting Issues

### Before Reporting
1. Check existing issues to avoid duplicates
2. Test with the latest version
3. Validate your configuration with `python scripts/validate_config.py`

### Issue Reports Should Include
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, deployment method)
- Relevant logs or error messages
- Configuration details (without sensitive data)

### Bug Report Template
Use the provided bug report template when creating issues.

## 🔍 Types of Contributions

### High-Priority Areas
- **Performance improvements**: Optimize video processing pipeline
- **Error handling**: Better error messages and recovery
- **Testing**: Add comprehensive test coverage
- **Documentation**: Improve setup and troubleshooting guides
- **Security**: Enhance security measures and validation

### Feature Ideas
- Support for different video formats
- Video quality optimization
- Batch processing capabilities
- Web interface for management
- Analytics and reporting
- Alternative cloud providers support

### Infrastructure Improvements
- CI/CD pipeline enhancements
- Monitoring and alerting
- Database integration for state management
- Queue system for high-volume processing
- Caching layers

## 📚 Resources

### External Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api/)
- [Google Drive API](https://developers.google.com/drive/api)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)

### Project Architecture
- RESTful API with FastAPI
- Async/await for concurrent processing
- Service-oriented architecture
- Docker containerization
- Google Cloud Platform deployment

## ❓ Questions?

- Create a GitHub issue for questions
- Check existing documentation first
- Provide context and details in your questions

## 🙏 Recognition

Contributors are recognized in the project README and release notes. Thank you for helping make this project better!

---

Happy contributing! 🎉