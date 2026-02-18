# AI App Template

## Overview
This is a template for building secure AI applications with built-in protection against prompt injections, abuse, and bad faith actors.

## Security Considerations

- ✓ Input validation and sanitization against prompt injections
- ✓ Rate limiting to prevent abuse and API cost runaway
- ✓ Output filtering for PII and harmful content
- ✓ Comprehensive audit logging of all user actions
- ✓ Environment-based configuration (no secrets in code)
- ✓ Error handling that doesn't expose system details

## Quick Start

### 1. Setup Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the App

```bash
python app.py
```

## Directory Structure

```
/
├── app.py              # Main application
├── config.py           # Configuration loader
├── .env.example        # Environment variables template
├── .env                # Local environment (DO NOT commit)
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── security_checklist.md  # Security verification checklist
```

## Security Checklist

- [ ] All API keys loaded from environment variables
- [ ] Input validation enabled and tested
- [ ] Rate limiting configured appropriately
- [ ] Output filtering enabled
- [ ] Audit logging configured
- [ ] Error handling verified (no secrets in errors)
- [ ] Dependencies up to date (run `pip check`)
- [ ] Tests passed (run `pytest tests/`)
- [ ] Security tests passed including prompt injection tests
- [ ] Rate limiting tested with stress tests

## Environment Variables

See `.env.example` for required variables.

**IMPORTANT**: Never commit `.env` file. It contains secrets.

## Configuration

Edit `config.py` to adjust:
- Rate limits (per minute, hour, day)
- Max input length
- Output length limits
- Allowed characters in input
- Blocked keywords
- PII masking behavior

## API Integration

This template uses `SecureAPIClient` from `shared/api-clients/` which provides:

1. **Input Validation**: Checks input length, format, and content
2. **Prompt Injection Detection**: Identifies common injection patterns
3. **Rate Limiting**: Prevents abuse and token overuse
4. **Output Filtering**: Removes PII and harmful content
5. **Audit Logging**: Logs all actions for security review

## Example Usage

```python
from shared.api_clients.secure_api_client import MockAPIClient

# Initialize client
client = MockAPIClient("test_api")

# Make secure API call
success, response, metadata = client.call_api(
    user_id="user123",
    prompt="What is AI?"
)

if success:
    print(response)
else:
    print(f"Error: {response}")
    print(f"Details: {metadata}")
```

## Testing

### Run All Tests

```bash
pytest tests/
```

### Run Security Tests

```bash
pytest tests/security/
```

### Test Prompt Injection Detection

```bash
pytest tests/security/test_prompt_injection.py -v
```

### Test Rate Limiting

```bash
pytest tests/security/test_rate_limiting.py -v
```

## Logs

- **Audit logs**: `logs/audit.log` - All user actions
- **Security logs**: `logs/security.log` - Security events only
- **Application logs**: `logs/app.log` - Application errors

Monitor security logs for attempted attacks.

## Best Practices

1. **Always validate user input** - Use provided validators
2. **Never trust AI outputs** - Always filter outputs
3. **Monitor logs regularly** - Review security logs for attacks
4. **Keep dependencies updated** - Run `pip install --upgrade -r requirements.txt`
5. **Test security measures** - Run security test suite regularly
6. **Never hardcode secrets** - Always use environment variables
7. **Use strong rate limits** - Adjust based on your use case
8. **Encrypt API keys** - Use secrets vaults in production

## Common Issues

**"Rate limit exceeded"**: Increase limits in `config.py` or wait for limit to reset

**"Injection attempt detected"**: Legitimate input flagged? Review and adjust sanitizer patterns

**"PII detected in output"**: Output was masked. Review for false positives

**"API key not found"**: Ensure API key is set in `.env`

## Deployment

See `/deploy` directory for:
- Docker configuration with security hardening
- Cloud deployment scripts
- Environment-specific security configurations

## Further Reading

- See `docs/security-guide.md` for detailed security practices
- See `docs/deployment-security.md` for deployment security checklist
- Check `tests/` for examples of security testing

## Support

For security concerns, review the audit logs and security logs. For other issues, check the application logs.
