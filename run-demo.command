#!/bin/sh
# Starts the fictional demo on this computer only.
cd -- "$(dirname -- "$0")" || exit 1
if [ -x .venv/bin/python ]; then
    demo_python=.venv/bin/python
elif command -v python >/dev/null 2>&1; then
    demo_python=python
else
    demo_python=python3
fi
exec "$demo_python" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false --browser.gatherUsageStats false
