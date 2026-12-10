"""
TerraSpectra Dashboard — Alternate Entrypoint inside `dashboard/`
Delegates cleanly to root `app.py` so both `streamlit run app.py` and
`streamlit run dashboard/app.py` work seamlessly.
"""

import os
import runpy

root_app = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app.py"))
runpy.run_path(root_app, run_name="__main__")
