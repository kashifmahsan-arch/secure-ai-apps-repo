# Security Checklist for Deployment

## Pre-deployment Security Verification

### Input Security
- [ ] Input validators are being used for all user input
- [ ] Maximum input length is set and enforced
- [ ] Character allowlist is configured
- [ ] Input validation is tested with malicious payloads
- [ ] Prompt injection detection is enabled and tested

### Rate Limiting & Abuse Prevention
- [ ] Rate limits are configured (per minute, hour, day)
- [ ] Rate limits tested with stress tests
- [ ] User identification is unique and secure
- [ ] Rate limiting logs are monitored

### Output Security
- [ ] Output filtering is enabled
- [ ] Harmful content detection is tested
- [ ] PII detection and masking is enabled
- [ ] Output length limits are enforced
- [ ] Outputs are tested for sensitive data leaks

### API Security
- [ ] API keys are stored in environment variables ONLY
- [ ] API keys are never logged or exposed in errors
- [ ] API calls have timeout limits
- [ ] Failed API calls don't expose sensitive details
- [ ] API response validation is in place

### Authentication & Authorization
- [ ] User IDs are validated and sanitized
- [ ] Access control is enforced (if applicable)
- [ ] Session management is secure (if applicable)
- [ ] Authentication is tested with invalid credentials
- [ ] Authorization is tested with insufficient permissions

### Logging & Monitoring
- [ ] Audit logging is enabled
- [ ] Security logs are monitored
- [ ] Sensitive data is not logged (passwords, API keys)
- [ ] Log files have proper permissions (not world-readable)
- [ ] Log rotation is configured
- [ ] Unusual activity alerts are configured

### Dependencies
- [ ] All dependencies are pinned to specific versions
- [ ] Dependencies are scanned for vulnerabilities (`pip audit`)
- [ ] Unused dependencies are removed
- [ ] Requirements.txt is reviewed and updated

### Error Handling
- [ ] Errors don't expose internal system details
- [ ] Stack traces are never shown to users
- [ ] Error messages are user-friendly but informative
- [ ] Logging includes full error details for debugging

### Secrets Management
- [ ] No secrets in code or comments
- [ ] No secrets in version control history
- [ ] Environment variables for all secrets
- [ ] Different secrets per environment (dev/prod)
- [ ] Secrets rotation policy defined
- [ ] `.env` file is in `.gitignore`

### Testing
- [ ] Unit tests pass
- [ ] Security tests pass (injection tests, etc.)
- [ ] Rate limiting is tested
- [ ] Input validation is tested with invalid inputs
- [ ] Output filtering is tested
- [ ] Error handling is tested

### Docker/Container (if applicable)
- [ ] Container runs as non-root user
- [ ] Secrets are passed as environment variables, not baked into image
- [ ] Base image is minimal and regularly updated
- [ ] No sensitive data in docker layers

### Deployment
- [ ] HTTPS/TLS is enabled for all connections
- [ ] Security headers are configured (CORS, CSP, etc.)
- [ ] Rate limiting that prevents token abuse is in place
- [ ] Monitoring and alerting are configured
- [ ] Rollback plan is documented
- [ ] Incident response plan is documented

### Documentation
- [ ] Security best practices are documented
- [ ] Known limitations and risks are documented
- [ ] Configuration options are documented
- [ ] API usage examples are documented
- [ ] Troubleshooting guide includes security issues

## Security Review Checklist

Before going to production:

1. **Code Review**: Security-focused code review completed
2. **Penetration Testing**: Basic penetration testing performed
3. **Dependency Audit**: All dependencies checked for vulnerabilities
4. **Security Testing**: All security test cases passed
5. **Compliance**: Compliance requirements verified (GDPR, etc.)
6. **Documentation**: Security documentation reviewed and approved

## Post-deployment Monitoring

- [ ] Security logs are monitored daily
- [ ] Failed validation attempts are reviewed
- [ ] Rate limit exceeded events are reviewed
- [ ] PII detection logs are reviewed weekly
- [ ] API call patterns are monitored for anomalies
- [ ] Dependency updates are applied promptly
- [ ] Security advisories are subscribed to

## Incident Response

If a security incident is detected:

1. Isolate the affected system
2. Review relevant security logs
3. Determine scope of compromise
4. Notify affected users if necessary
5. Apply fixes and patches
6. Update documentation with lessons learned

## Regular Maintenance

- Weekly: Review security logs for anomalies
- Monthly: Update dependencies
- Quarterly: Security testing and code review
- Yearly: Full security audit

---

**Last Reviewed**: [DATE]
**Next Review Due**: [DATE]
**Reviewed By**: [NAME]
