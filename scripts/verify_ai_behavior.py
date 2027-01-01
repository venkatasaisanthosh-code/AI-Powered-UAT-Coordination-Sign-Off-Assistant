import os
import sys
from pathlib import Path

# Add backend directory to path
backend_path = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(backend_path))

from app.modules.requirements.ai import extract_requirements, AIProviderError

def main():
    sample_arbitrary_brd = """# Fleet Logistics Platform Specification

## Section 1: Dispatch Control
1.1 Dispatch operators must be able to assign available vehicles to scheduled delivery routes.
1.2 Route assignment cannot proceed if the designated driver license is expired.
1.3 The interface should look modern, fast, and pleasant.

## Section 2: Fuel Tracking & Reimbursements
2.1 Drivers shall upload receipt images for fuel purchases exceeding INR 5,000.
2.2 Reimbursement claims must be verified against GPS timestamps.
"""

    print("=== 1. ARBITRARY BRD HEURISTIC EXTRACTION ===")
    result = extract_requirements(sample_arbitrary_brd, mode="fixture")
    print("Provider:", result.provider)
    print("Model:", result.model)
    print("Mode:", result.mode)
    print("Extracted criteria count:", len(result.criteria))
    for c in result.criteria:
        print(f"  [{c.key}] {c.title} (Mandatory={c.is_mandatory}, Ambiguity={c.ambiguity})")
        print(f"       Source: {c.source_location} -> \"{c.source_excerpt[:70]}...\"")
        if c.missing_details:
            print(f"       Flag: {c.missing_details}")

    assert len(result.criteria) >= 4, "Expected at least 4 criteria extracted"
    assert result.mode == "nlp_heuristic"
    assert result.provider == "heuristic-nlp-engine"

    print("\n=== 2. LIVE AI STRICT ERROR HANDLING (NO SILENT FALLBACK) ===")
    # Ensure keys are unset for test
    os.environ.pop("OPENAI_API_KEY", None)
    os.environ.pop("GEMINI_API_KEY", None)

    for prov in ["openai", "gemini"]:
        try:
            extract_requirements(sample_arbitrary_brd, mode="live", provider=prov)
            raise AssertionError(f"Expected AIProviderError for {prov} when API key is missing")
        except AIProviderError as err:
            print(f"VERIFIED: {prov} raised expected AIProviderError:")
            print(f"  {err}\n")

    print("=== ALL AI ADAPTER BEHAVIORS SUCCESSFULLY VERIFIED ===")

if __name__ == "__main__":
    main()
