"""
SkillBridge AI - Pytest Configuration & Common Fixtures
"""
import os
import sys
import pytest

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.connectors.google_drive import MockDriveClient
from app.orchestration.workflow_engine import WorkflowEngine


@pytest.fixture
def mock_drive():
    return MockDriveClient()


@pytest.fixture
def workflow_engine_instance():
    return WorkflowEngine()


@pytest.fixture
def sample_biology_text():
    return (
        "# Biology 101: Cellular Respiration\n"
        "Date: 2026-10-22\n\n"
        "## Glycolysis and Pyruvate Oxidation\n"
        "Glycolysis occurs in the cytoplasm and breaks glucose down into two pyruvates, netting 2 ATP and 2 NADH.\n"
        "- **Glycolysis**: Anaerobic cytoplasmic pathway splitting glucose into 2 pyruvate molecules.\n"
        "- **Pyruvate Oxidation**: Mitochondrial conversion of pyruvate to Acetyl-CoA releasing CO2.\n\n"
        "## Citric Acid Cycle\n"
        "The Krebs cycle occurs in the mitochondrial matrix, producing ATP, NADH, and FADH2.\n"
        "- **Krebs Cycle**: Enzymatic matrix cycle generating electron carriers.\n"
        "- **ATP Synthase**: Enzyme converting proton gradient into ATP.\n"
    )


@pytest.fixture
def sample_ledger_rows():
    return [
        {
            "Date": "2026-03-01",
            "Transaction_ID": "TXN-001",
            "Description": "Consulting Income",
            "Category": "Revenue",
            "Type": "Credit",
            "Amount": "4500.00",
            "Currency": "USD",
        },
        {
            "Date": "2026-03-05",
            "Transaction_ID": "TXN-002",
            "Description": "AWS Cloud Hosting",
            "Category": "Infrastructure",
            "Type": "Debit",
            "Amount": "320.50",
            "Currency": "USD",
        },
        {
            "Date": "2026-03-12",
            "Transaction_ID": "TXN-003",
            "Description": "Office Supplies",
            "Category": "Office",
            "Type": "Debit",
            "Amount": "145.25",
            "Currency": "USD",
        },
    ]
