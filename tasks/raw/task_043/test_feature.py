"""Tests for the task deduplication feature in todo_cli."""

import pytest

from src.manager import TaskManager
from src.models import TodoError


def test_deduplicate_no_duplicates() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Buy milk")
    t2 = mgr.add_task("Walk dog")
    removed = mgr.deduplicate_tasks()
    assert removed == []
    assert len(mgr.list_tasks()) == 2
    assert mgr.get_task(t1.id) == t1
    assert mgr.get_task(t2.id) == t2


def test_deduplicate_exact_duplicates() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("Buy milk")
    t2 = mgr.add_task("Buy milk")
    t3 = mgr.add_task("Walk dog")
    t4 = mgr.add_task("Buy milk")

    removed = mgr.deduplicate_tasks()

    assert removed == [t2, t4]
    remaining = mgr.list_tasks()
    assert remaining == [t1, t3]


def test_deduplicate_case_insensitive_and_whitespace() -> None:
    mgr = TaskManager()
    t1 = mgr.add_task("  Buy Milk  ")
    t2 = mgr.add_task("buy milk")
    t3 = mgr.add_task("BUY MILK")

    removed = mgr.deduplicate_tasks()

    assert removed == [t2, t3]
    assert mgr.list_tasks() == [t1]


def test_deduplicate_empty_manager() -> None:
    mgr = TaskManager()
    removed = mgr.deduplicate_tasks()
    assert removed == []
    assert mgr.list_tasks() == []
