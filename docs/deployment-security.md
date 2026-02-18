# Deployment Security Checklist

## Pre-Deployment Security Review

### 1. Secrets Management

- [ ] No API keys or secrets in code
- [ ] No API keys in version control history
- [ ] All secrets in environment variables
- [ ] Different secrets per environment (dev/staging/prod)
- [ ] Secrets rotation policy defined
- [ ] Secrets backup plan documented

### 2. Dependency Security

- [ ] All dependencies pinned to specific versions
- [ ] No unnecessary dependencies
- [ ] Dependencies scanned with `pip audit`
- [ ] No known vulnerabilities in dependencies
- [ ] Dependency update policy defined
- [ ] Security advisories subscribed (e.g., GitHub)

### 3. Code Quality

- [ ] Code reviewed for security issues
- [ ] Linting passed (pylint, flake8)
- [ ] Static analysis passed (bandit)
- [ ] No hardcoded credentials or URLs
- [ ] No debug mode enabled in production
- [ ] Error messages don't leak sensitive info

### 4. Input/Output Security

- [ ] Input validation enabled
- [ ] Input length limits enforced
- [ ] Rate limiting configured
- [ ] Prompt injection detection enabled
- [ ] Output filtering enabled
- [ ] PII detection and masking enabled

### 5. Logging & Monitoring

- [ ] Audit logging configured
- [ ] Security log separate from application log
- [ ] Log rotation configured
- [ ] Sensitive data not logged (passwords, keys, PII)
- [ ] Log file permissions set correctly (not world-readable)
- [ ] Monitoring and alerting configured
- [ ] Log aggregation system (if distributed)

### 6. Authentication & Authorization

- [ ] User authentication required (if applicable)
- [ ] Password policies configured
- [ ] API key management implemented
- [ ] Session management secure
- [ ] Access control enforced
- [ ] Rate limiting by user/API key

### 7. API Security

- [ ] HTTPS/TLS required for all external communication
- [ ] Certificate validity checked
- [ ] API endpoints authenticated
- [ ] API response validation implemented
- [ ] CORS headers configured properly
- [ ] CSRF protection enabled (if web app)

### 8. Testing

- [ ] All tests pass
- [ ] Security tests pass (injection, rate limiting, etc.)
- [ ] Load testing completed
- [ ] Failure scenarios tested
- [ ] Recovery procedures tested

### 9. Documentation

- [ ] Security guide reviewed
- [ ] Configuration documented
- [ ] Deployment procedure documented
- [ ] Incident response plan documented
- [ ] Rollback procedure documented
- [ ] Emergency contacts documented

## Docker Deployment

### Dockerfile Security

```dockerfile
# ✓ Good practices
FROM python:3.11-slim

# Run as non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Remove unnecessary files
RUN rm -rf .git .env .env.* *.log

USER appuser

# Add health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health')"

CMD ["python", "app.py"]
```

### Build Security

```bash
# ✓ Fix known vulnerabilities in base image
docker build --build-arg BASE_IMAGE=python:3.11-slim-bookworm .

# Scan for vulnerabilities
docker scan <image-id>

# Use minimal base image
docker build -t myapp --target production .
```

### Runtime Security

```bash
# Don't run as root
docker run --user 1000:1000 myapp

# Read-only filesystem where possible
docker run --read-only --tmpfs /tmp myapp

# Resource limits
docker run --memory 512m --cpus 0.5 myapp

# Drop unnecessary capabilities
docker run --cap-drop=ALL --cap-add=NET_BIND_SERVICE myapp
```

## Cloud Deployment

### AWS
- [ ] IAM roles configured with minimal permissions
- [ ] Secrets stored in AWS Secrets Manager
- [ ] VPC configured with security groups
- [ ] CloudWatch logs configured
- [ ] Auto-scaling configured with security rules
- [ ] WAF rules configured
- [ ] DDoS protection enabled (Shield)

### Google Cloud
- [ ] Service accounts with minimal permissions
- [ ] Secrets in Secret Manager
- [ ] VPC configured with firewall rules
- [ ] Cloud Logging configured
- [ ] Autoscaling with security rules
- [ ] Cloud Armor configured

### Azure
- [ ] Managed identities configured
- [ ] Key Vault for secrets
- [ ] Network security groups configured
- [ ] Azure Monitor logging
- [ ] Auto-scaling rules
- [ ] Application Gateway with WAF

## Runtime Security

### Environment Variables

```bash
# ✓ Load from secure location
export API_KEY=$(aws secretsmanager get-secret-value --secret-id api-key --query SecretString --output text)

# ✓ Don't echo secrets
echo "API key loaded" # Not: echo "API key: $API_KEY"

# ✓ Limit access to environment
chmod 600 .env
```

### File Permissions

```bash
# Log files
chmod 640 logs/*.log
chown appuser:appgroup logs/

# Config files
chmod 640 config.py
chown appuser:appgroup config.py

# Application directory
chmod 750 /app
chown appuser:appgroup /app
```

### Network Security

```python
# ✓ Use HTTPS only
ALLOWED_HOSTS = ["example.com"]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# ✓ CORS configuration
CORS_ALLOWED_ORIGINS = [
    "https://example.com",
    "https://app.example.com",
]

# ✗ Don't allow all origins
# CORS_ALLOWED_ORIGINS = "*"
```

## Monitoring & Alerting

### Metrics to Monitor

```python
# Application metrics
metrics = {
    "request_latency": "milliseconds",
    "error_rate": "percentage",
    "tokens_used": "count",
    "api_calls": "count/minute",
}

# Security metrics
security_metrics = {
    "failed_validations": "count",
    "rate_limit_exceeded": "count",
    "injection_attempts": "count",
    "pii_detections": "count",
    "access_denied": "count",
}
```

### Alert Thresholds

```python
# Create alerts for
alerts = {
    "injection_attempt": "immediate",
    "rate_limit_exceeded": "if > 10/minute",
    "validation_failure": "if > 20/hour",
    "api_error_rate": "if > 5%",
    "high_latency": "if > 5 seconds",
    "cost_exceeded": "if > $100/day",
}
```

### Log Analysis

```bash
# Check for attack patterns
grep "injection_attempt" logs/security.log | wc -l

# Find error spikes
grep "ERROR" logs/app.log | grep "$(date +%H)" | wc -l

# Monitor rate limit usage
tail -f logs/security.log | grep "rate_limit_exceeded"
```

## Incident Response

### Security Incident Handler

```python
def handle_security_incident(event_type, severity, user_id):
    """Handle security incidents during runtime."""

    if severity == "critical":
        # Immediate action
        log_incident(event_type, user_id)
        alert_security_team()

        if event_type == "injection_attempt":
            block_user(user_id)
        elif event_type == "token_exhaustion":
            reduce_rate_limits(user_id)

    elif severity == "high":
        log_incident(event_type, user_id)
        if recurring_pattern(user_id):
            block_user(user_id)
```

### Incident Triage

1. **Detect**: Automated alerts or manual discovery
2. **Assess**: Severity classification (critical, high, medium, low)
3. **Isolate**: Stop malicious activity
4. **Investigate**: Determine root cause and scope
5. **Remediate**: Fix the issue
6. **Verify**: Confirm fix works
7. **Document**: Record lessons learned
8. **Notify**: If users were affected

### Rollback Plan

```bash
#!/bin/bash
# Rollback script

# Stop current deployment
kubectl rollout undo deployment/ai-app

# Or for manual deployments
git checkout $PREVIOUS_VERSION
pip install -r requirements.txt
systemctl restart ai-app

# Verify
curl https://api.example.com/health
```

## Post-Deployment

### First Week

- [ ] Monitor logs for errors/attacks
- [ ] Check performance metrics
- [ ] Verify alerting is working
- [ ] Test incident response procedures
- [ ] Collect user feedback

### Monthly

- [ ] Review security logs
- [ ] Update dependencies
- [ ] Run security tests
- [ ] Review access logs
- [ ] Check cost trends

### Quarterly

- [ ] Full security audit
- [ ] Penetration testing
- [ ] Architecture review
- [ ] Disaster recovery test
- [ ] Compliance verification

## Security Contacts

- **Security Team**: [email/phone]
- **On-Call Engineer**: [rotation]
- **Incident Manager**: [contact]
- **Compliance Officer**: [contact]

## Resources

- Security Guide: `/docs/security-guide.md`
- Configuration: `/docs/deployment-security.md`
- Test Suite: `/tests/security/`
- Monitoring: [link to monitoring dashboard]
- Logs: [link to log aggregation]

---

**Last Updated**: February 2025
**Review Frequency**: Before each deployment
**Approved By**: [Security Team]
