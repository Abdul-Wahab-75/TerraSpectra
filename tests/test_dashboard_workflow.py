"""
TerraSpectra Dashboard & Prediction Interaction Pytest Suite (Abdul - Day 14)
"""

import os
from streamlit.testing.v1 import AppTest

MAIN_PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def test_root_app_navigation_renders():
    at = AppTest.from_file(os.path.join(MAIN_PROJ, "app.py"), default_timeout=20)
    at.run()
    assert not at.exception


def test_disease_prediction_interactive_workflow():
    at = AppTest.from_file(os.path.join(MAIN_PROJ, "dashboard", "pages", "03_Disease_Prediction.py"), default_timeout=20)
    at.run()
    assert not at.exception
    # Click "Run Explainable Hyperspectral Diagnosis" button
    at.button[0].click().run(timeout=20)
    assert not at.exception
    # Verify download button appears after diagnosis
    assert len(at.get("download_button")) >= 1


def test_temporal_analysis_page_renders():
    at = AppTest.from_file(os.path.join(MAIN_PROJ, "dashboard", "pages", "05_Temporal_Analysis.py"), default_timeout=20)
    at.run()
    assert not at.exception
