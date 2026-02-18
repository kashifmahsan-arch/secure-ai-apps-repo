# Secure AI Apps Repository

A comprehensive repository structure for building, testing, and deploying secure AI applications with built-in protection against prompt injections, abuse, and bad faith actors.

## Overview

This repository provides a secure foundation for creating AI applications with:

- **Prompt Injection Protection**: Multi-layer detection of prompt injection attempts
- **Rate Limiting**: Prevent abuse and token exhaustion attacks
- **Input Validation**: Comprehensive input validation and sanitization
- **Output Filtering**: PII detection/masking and harmful content filtering
- **Audit Logging**: Complete audit trails of all user actions and security events
- **Secure Configuration**: Environment-based config management
- **Security Testing**: Comprehensive test suite for security validation
- **Deployment Security**: Docker and cloud deployment configurations

## Structure

```
secure-ai-apps-repo/
├── /apps                          # AI application examples
│   ├── /app-template             # Template for new apps
│   ├── /chatbot-basic            # Simple chatbot example
│   ├── /rag-example              # Retrieval-Augmented Generation app
│   └── /agent-app                # AI agent with action guardrails
│
├── /shared                        # Shared security and utility modules
│   ├── /api-clients              # API wrappers with security
│   ├── /security                 # Security modules
│   │   ├── /validators           # Input validation, rate limiting, audit logs
│   │   ├── /sanitizers           # Prompt injection detection
│   │   └── /filters              # Output filtering and PII detection
│   ├── /utils                    # Common utilities
│   └── /config                   # Shared configuration
│
├── /docs                         # Documentation
│   ├── security-guide.md         # Security best practices
│   └── deployment-security.md    # Deployment checklist
│
├── /deploy                       # Deployment configurations
│   ├── /docker                   # Dockerfile with security hardening
│   ├── /scripts                  # Deployment automation
│   └── /cloud                    # Cloud provider configs
│
├── /tests                        # Comprehensive test suite
│   ├── /prompt-injection-tests   # Prompt injection attack tests
│   ├── /abuse-tests              # Rate limiting and abuse tests
│   └── /output-safety-tests      # Output filtering tests
│
└── Configuration files
    ├── README.md                 # This file
    ├── .gitignore                # Git ignore rules
    └── requirements.txt          # Root dependencies
```

## Quick Start

### 1. Clone and Setup

```bash
git clone <repo-url>
cd secure-ai-apps-repo
```

### 2. Create a New App

```bash
# Copy the template
cp -r apps/app-template apps/my-app
cd apps/my-app

# Configure environment
cp .env.example .env
# Edit .env with your API key
nano .env

# Install dependencies
pip install -r requirements.txt
```

### 3. Run Security Tests

```bash
# Test for prompt injection vulnerabilities
pytest tests/prompt-injection-tests/ -v

# Test rate limiting
pytest tests/abuse-tests/ -v

# Test output safety
pytest tests/output-safety-tests/ -v
```

### 4. Run Your App

```bash
cd apps/my-app
python app.py
```

## Key Features

### Security Modules

#### InputValidator
Validates user input for type, length, format, and patterns.

```python
from shared.security.validators.input_validator import validate_input, InputType

is_valid, error = validate_input(user_input, InputType.STRING, max_length=1000)
```

#### PromptInjectionSanitizer
Detects and prevents prompt injection attacks.

```python
from shared.security.sanitizers.prompt_injection_sanitizer import check_prompt_safety

is_safe, analysis = check_prompt_safety(user_input)
if not is_safe:
    log_security_event(analysis)
```

#### OutputFilter
Removes PII and harmful content from AI outputs.

```python
from shared.security.filters.output_filter import filter_output

is_safe, filtered_text = filter_output(ai_response)
```

#### RateLimiter
Prevents abuse through rate limiting.

```python
from shared.security.validators.rate_limiter import check_rate_limit

is_allowed, info = check_rate_limit(user_id)
if not is_allowed:
    return error_response
```

#### AuditLogger
Tracks all user actions and security events.

```python
from shared.security.validators.audit_logger import log_user_action

log_user_action(user_id, "query", status="success", details={...})
```

### API Client Wrapper

Secure API wrapper that applies all security checks automatically.

```python
from shared.api_clients.secure_api_client import MockAPIClient

client = MockAPIClient("openai")
success, response, metadata = client.call_api(user_id="user123", prompt="...")
```

## Documentation

- **[Security Guide](docs/security-guide.md)** - Comprehensive security best practices
- **[Deployment Security](docs/deployment-security.md)** - Pre and post-deployment checklist
- **[App Template README](apps/app-template/README.md)** - How to create new apps

## Testing

### Run All Tests

```bash
pytest tests/ -v --cov=shared/security
```

### Test by Category

```bash
# Prompt injection detection
pytest tests/prompt-injection-tests/ -v

# Rate limiting and abuse prevention
pytest tests/abuse-tests/ -v

# Output safety and filtering
pytest tests/output-safety-tests/ -v
```

### Security Scanning

```bash
# Check for dependency vulnerabilities
pip audit

# Scan code for security issues
bandit -r shared/

# Run linting
pylint shared/
```

## Configuration

### Environment Variables

Each app uses environment variables for configuration:

```bash
# API Configuration
API_KEY=your_key_here
API_NAME=openai

# Rate Limiting
RATE_LIMIT_PER_MINUTE=30
RATE_LIMIT_PER_HOUR=500
RATE_LIMIT_PER_DAY=5000

# Security
FILTER_PII=true
MASK_PII=true
BLOCK_HARMFUL_CONTENT=true

# Logging
LOG_LEVEL=INFO
LOG_DIR=./logs
```

See `.env.example` files in each app for full configuration options.

## Security Architecture

### Threat Model

The repository protects against:

1. **Prompt Injection Attacks** - Pattern detection, input sanitization
2. **Token Exhaustion** - Rate limiting, output length limits
3. **PII Leakage** - PII detection and masking
4. **Abuse/Spam** - Rate limiting by user, IP, API key
5. **Malicious Content** - Content filtering and validation

### Defense Layers

```
User Input
    ↓
[Rate Limiter] - Prevent abuse
    ↓
[Input Validator] - Type/length/format validation
    ↓
[Injection Detector] - Pattern matching for injection attempts
    ↓
[Input Sanitizer] - Remove dangerous characters
    ↓
➜ API Call
    ↓
[Output Filter] - Check for harmful content
    ↓
[PII Detector] - Identify sensitive information
    ↓
[PII Masker] - Redact sensitive data
    ↓
[Length Limiter] - Enforce output length limits
    ↓
[Audit Logger] - Log all actions
    ↓
User Response
```

## Deployment

### Docker

```bash
cd deploy/docker
docker build -t secure-ai-app .
docker run \
  -e API_KEY="your-key" \
  -e ENVIRONMENT="production" \
  -v logs:/app/logs \
  secure-ai-app
```

### Cloud Providers

See `/deploy/cloud` for:
- AWS deployment scripts
- Google Cloud deployment scripts
- Azure deployment scripts

## Best Practices

1. **Always validate input** - Use provided validators
2. **Never trust AI outputs** - Always filter outputs
3. **Monitor security logs** - Review logs regularly for attacks
4. **Keep dependencies updated** - Run `pip audit` frequently
5. **Test security measures** - Run test suite regularly
6. **Use environment variables** - Never hardcode secrets
7. **Set appropriate rate limits** - Adjust based on use case
8. **Implement monitoring** - Set up alerts for security events

## Common Attacks & Defenses

### Prompt Injection
**Attack**: Manipulating input to override system instructions
**Defense**: Pattern detection, input sanitization, structure separation

### Token Exhaustion
**Attack**: Large inputs/many requests to exhaust API quota
**Defense**: Input length limits, rate limiting, output length limits

### PII Extraction
**Attack**: Crafting queries to leak personal information
**Defense**: PII detection, masking, access control

### Model Jailbreaking
**Attack**: Prompts designed to bypass model safety features
**Defense**: Output filtering, content moderation, monitoring

### Distributed Attacks
**Attack**: Multiple users/IPs attacking simultaneously
**Defense**: Per-user rate limiting, IP-based blocking, monitoring

## Contributing

When adding new security features:

1. Add implementation to `/shared/security`
2. Add tests to `/tests`
3. Update documentation in `/docs`
4. Update apps to use new features
5. Run full test suite
6. Document in README

## License

[Your License Here]

## Support

- **Security Issues**: Report to security@example.com
- **General Issues**: Use GitHub issues
- **Questions**: Check documentation in `/docs`

## Roadmap

- [ ] OpenAI API client implementation
- [ ] Anthropic Claude API client
- [ ] Redis-backed rate limiting
- [ ] Kubernetes deployment config
- [ ] Multi-language support (Go, Node.js)
- [ ] Advanced anomaly detection
- [ ] Machine learning-based filtering

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [AI Security Guidelines](https://openai.com/security/)
- [Prompt Injection Explained](https://github.com/greshake/llm-security)

---

**Last Updated**: February 2025
**Maintained By**: [Your Name/Team]
**Version**: 1.0.0
