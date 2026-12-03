"""Command-line interface for todo_cli using argparse."""

import argparse
from typing import List, Optional

from src.manager import TaskManager
from src.models import VALID_PRIORITIES, Task, TodoError


def build_parser() -> argparse.ArgumentParser:
    """Create and return the ArgumentParser for the todo CLI."""
    parser = argparse.ArgumentParser(prog="todo", description="Manage a list of tasks.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Add a new task.")
    add_p.add_argument("title", help="Task title")
    add_p.add_argument(
        "--priority",
        choices=VALID_PRIORITIES,
        default="medium",
        help="Task priority",
    )
    add_p.add_argument("--tag", action="append", default=[], help="Optional tag (repeatable)")

    done_p = subparsers.add_parser("done", help="Mark a task as completed.")
    done_p.add_argument("task_id", type=int, help="ID of task to mark done")

    delete_p = subparsers.add_parser("delete", help="Delete a task by ID.")
    delete_p.add_argument("task_id", type=int, help="ID of task to delete")

    list_p = subparsers.add_parser("list", help="List tasks.")
    status_group = list_p.add_mutually_exclusive_group()
    status_group.add_argument("--done", action="store_true", help="Show only done tasks")
    status_group.add_argument("--open", action="store_true", help="Show only open tasks")
    list_p.add_argument("--priority", choices=VALID_PRIORITIES, default=None)

    return parser


def format_tasks(tasks: List[Task]) -> str:
    """Format a list of tasks into readable lines for terminal display."""
    if not tasks:
        return "No tasks found."
    lines = []
    for task in tasks:
        box = "x" if task.done else " "
        tag_str = f" [{', '.join(task.tags)}]" if task.tags else ""
        lines.append(f"[{box}] #{task.id} ({task.priority}) {task.title}{tag_str}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None, manager: Optional[TaskManager] = None) -> int:
    """Parse CLI arguments, execute the command against manager, and return exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    mgr = manager if manager is not None else TaskManager()

    try:
        if args.command == "add":
            task = mgr.add_task(args.title, priority=args.priority, tags=args.tag)
            print(f"Added #{task.id}: {task.title} ({task.priority})")
        elif args.command == "done":
            task = mgr.mark_done(args.task_id)
            print(f"Completed #{task.id}: {task.title}")
        elif args.command == "delete":
            task = mgr.delete_task(args.task_id)
            print(f"Deleted #{task.id}: {task.title}")
        elif args.command == "list":
            done_filter: Optional[bool] = None
            if args.done:
                done_filter = True
            elif args.open:
                done_filter = False
            tasks = mgr.list_tasks(done=done_filter, priority=args.priority)
            print(format_tasks(tasks))
    except TodoError as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
