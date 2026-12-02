import argparse
from pathlib import Path

from agent_playbooks.validate import validate_file

EXAMPLES = """examples:
  agent-playbooks validate .agents/orchestration/playbooks/feature.md
  agent-playbooks validate examples/*.md

Each problem prints as '<file>: <rule>: <message>'. Exit 1 when any file has a problem."""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-playbooks", epilog=EXAMPLES, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check playbook files against the spec", epilog=EXAMPLES, formatter_class=argparse.RawDescriptionHelpFormatter)
    validate.add_argument("files", nargs="+", type=Path)
    arguments = parser.parse_args(argv)
    problem_count = 0
    for path in arguments.files:
        for problem in validate_file(path):
            print(f"{path}: {problem.rule}: {problem.message}")
            problem_count += 1
    print(f"{len(arguments.files)} file(s) checked, {problem_count} problem(s)")
    return 1 if problem_count else 0
