import pytest
from src.manager import TaskManager
from src.cli import main
from src.models import TodoError


def test_manager_list_tasks_by_tag() -> None:
    mgr = TaskManager()
    mgr.add_task("Buy milk", priority="low", tags=["grocery", "home"])
    mgr.add_task("Pay bills", priority="high", tags=["finance"])
    mgr.add_task("Clean room", priority="medium", tags=["home"])

    home_tasks = mgr.list_tasks(tag="home")
    assert len(home_tasks) == 2
    assert {t.id for t in home_tasks} == {1, 3}

    grocery_tasks = mgr.list_tasks(tag="GROCERY")  # Case-insensitive tag lookup
    assert len(grocery_tasks) == 1
    assert grocery_tasks[0].id == 1

    missing_tasks = mgr.list_tasks(tag="work")
    assert len(missing_tasks) == 0


def test_manager_list_tasks_by_search() -> None:
    mgr = TaskManager()
    mgr.add_task("Buy organic milk")
    mgr.add_task("Pay electricity bill")
    mgr.add_task("Buy fresh bread")

    buy_tasks = mgr.list_tasks(search="buy")
    assert len(buy_tasks) == 2
    assert {t.id for t in buy_tasks} == {1, 3}

    elec_tasks = mgr.list_tasks(search="ELECTRICITY")
    assert len(elec_tasks) == 1
    assert elec_tasks[0].id == 2

    assert len(mgr.list_tasks(search="nonexistent")) == 0


def test_manager_list_tasks_combined_filters() -> None:
    mgr = TaskManager()
    mgr.add_task("Buy milk", priority="medium", tags=["grocery"])
    mgr.add_task("Buy eggs", priority="high", tags=["grocery"])
    mgr.add_task("Sell car", priority="high", tags=["auto"])

    # Combine priority=high and tag=grocery
    results = mgr.list_tasks(priority="high", tag="grocery")
    assert len(results) == 1
    assert results[0].id == 2

    # Combine search=buy and tag=grocery
    results2 = mgr.list_tasks(search="buy", tag="grocery")
    assert len(results2) == 2


def test_cli_list_with_tag_and_search(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    mgr.add_task("Finish report", priority="high", tags=["work", "urgent"])
    mgr.add_task("Fix bug", priority="medium", tags=["work"])

    exit_code = main(["list", "--tag", "WORK"], manager=mgr)
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Finish report" in captured.out
    assert "Fix bug" in captured.out

    exit_code2 = main(["list", "--search", "report"], manager=mgr)
    captured2 = capsys.readouterr()
    assert exit_code2 == 0
    assert "Finish report" in captured2.out
    assert "Fix bug" not in captured2.out


def test_cli_list_combined_arguments(capsys: pytest.CaptureFixture[str]) -> None:
    mgr = TaskManager()
    mgr.add_task("Review PR", priority="high", tags=["code"])
    mgr.add_task("Write documentation", priority="low", tags=["docs"])

    exit_code = main(["list", "--priority", "high", "--tag", "code"], manager=mgr)
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Review PR" in captured.out
    assert "Write documentation" not in captured.out
