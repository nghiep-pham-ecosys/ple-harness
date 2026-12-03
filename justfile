# Local checks for ple-harness.
ci:
    gitleaks git --redact --no-banner .
    python3 -m py_compile serve.py taskbridge.py
