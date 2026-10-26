#!/bin/sh
set -u
mkdir -p /logs/verifier
printf '0' > /logs/verifier/reward.txt
chmod 644 /logs/verifier/reward.txt
# Leave a valid failure report if pytest cannot start or the reporting plugin crashes.
cat > /logs/verifier/ctrf.json <<'EOF'
{"results":{"tool":{"name":"pytest","version":"8.4.1"},"summary":{"tests":1,"passed":0,"failed":1,"pending":0,"skipped":0,"other":0},"tests":[{"name":"verifier startup","status":"failed","duration":0}]}}
EOF
cd /tests || exit 0
pytest -q --ctrf /logs/verifier/ctrf.json /tests/test_recovery.py
status=$?
if [ "$status" -eq 0 ]; then printf '1' > /logs/verifier/reward.txt; else printf '0' > /logs/verifier/reward.txt; fi
exit 0
