"""
SkillBridge AI — Command Line Interface Runner
Provides an ergonomic CLI to run workflows directly from the terminal.
"""
import sys
import argparse
from app.orchestration.workflow_engine import workflow_engine

DEMO_PROMPTS = {
    "study": "Find this week's class notes in my Drive and make study notes from them.",
    "notes": "Find this week's class notes in my Drive and make study notes from them.",
    "ledger": "Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive.",
    "accounting": "Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive.",
    "ambiguity": "Find Chemistry class notes in my Drive and make study notes from them.",
}


def main():
    parser = argparse.ArgumentParser(
        description="SkillBridge AI - Connected Skill Workflow Automation CLI",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        default=None,
        help="Natural-language sentence to execute against connected Drive data."
    )
    parser.add_argument(
        "--demo",
        choices=["study", "notes", "ledger", "accounting", "ambiguity"],
        help="Run a predefined demo scenario."
    )
    parser.add_argument(
        "--file-id",
        dest="file_id",
        default=None,
        help="Explicit Drive file ID to resolve ambiguous matches."
    )

    args = parser.parse_args()

    prompt_to_run = None
    if args.demo:
        prompt_to_run = DEMO_PROMPTS[args.demo]
        print(f"\n[DEMO SCENARIO: {args.demo.upper()}] Prompt: '{prompt_to_run}'\n")
    elif args.prompt:
        prompt_to_run = args.prompt
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python cli.py \"Find this week's class notes in my Drive and make study notes from them.\"")
        print("  python cli.py --demo study")
        print("  python cli.py --demo ledger")
        print("  python cli.py --demo ambiguity")
        sys.exit(0)

    res = workflow_engine.execute_workflow(prompt_to_run, selected_file_id=args.file_id)

    print("=" * 60)
    print(f"Workflow ID:  {res.workflow_id}")
    print(f"Status:       {res.status.upper()}")
    print(f"Skill:        {res.skill_selected or 'None'}")
    print(f"Drive Source: {'Mock/Offline Demo Provider' if res.is_mock_drive else 'Live Authorized Google Drive'}")
    print("=" * 60)

    if res.status == "needs_clarification":
        print(f"\n[CLARIFICATION REQUIRED]: {res.clarification_message}\n")
        if res.candidate_documents:
            print("Candidate Documents:")
            for cand in res.candidate_documents:
                print(f" - [{cand.id}] {cand.name} ({cand.mimeType})")
            print(f"\nTo select a document, run:\n  python cli.py \"{prompt_to_run}\" --file-id <chosen-id>")
    elif res.status == "failed":
        print(f"\n[EXECUTION FAILED]: {res.clarification_message or 'Unknown error'}")
        if res.warnings:
            for w in res.warnings:
                print(f" - Warning: {w}")
    else:
        print("\n" + res.result_markdown + "\n")
        if res.warnings:
            print("-" * 60)
            print("Observations & Warnings:")
            for w in res.warnings:
                print(f" - {w}")


if __name__ == "__main__":
    main()
