# Local checks for ple-harness.
ci:
    gitleaks git --redact --no-banner .
    python3 -m py_compile serve.py taskbridge.py scripts/runguard.py
    bash -n scripts/vm-second-model.sh
    uv run --no-project --python 3.12 --with-requirements requirements.txt python -m unittest discover -s tests
