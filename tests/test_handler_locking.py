import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from core.handler import TodoHandler


def add_task(path, number):
    handler = TodoHandler(path)
    return handler.add_row(
        f"| [ ] | P2 | concurrent task {number} | Work | | 2026-09-11 | |"
    )


class TodoHandlerLockingTests(unittest.TestCase):
    def test_concurrent_processes_do_not_lose_rows(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            todo_path = str(Path(temp_dir) / "todo.md")
            with ProcessPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(add_task, [todo_path] * 12, range(12)))

            self.assertTrue(all(results))
            tasks = TodoHandler(todo_path).get_tasks()
            self.assertEqual(12, len(tasks))
            self.assertEqual(
                {f"concurrent task {number}" for number in range(12)},
                {task["task"] for task in tasks},
            )

    def test_mutations_remain_consistent_with_atomic_writes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            todo_path = str(Path(temp_dir) / "todo.md")
            handler = TodoHandler(todo_path)
            self.assertTrue(handler.add_row(
                "| [ ] | P2 | task | Work | | 2026-09-11 | memo |"
            ))
            self.assertTrue(handler.mark_done("1")[0])
            self.assertTrue(handler.edit_task("1", "changed")[0])
            self.assertTrue(handler.update_priority("1", "P1")[0])
            self.assertTrue(handler.update_deadline("1", "2026-09-12")[0])
            self.assertTrue(handler.update_memo("1", "note")[0])
            task = handler.get_tasks()[0]
            self.assertEqual(
                ("[x]", "changed", "P1", "2026-09-12", "note"),
                (task["status"], task["task"], task["priority"], task["deadline"], task["memo"]),
            )
            self.assertTrue(handler.undo_last()[0])
            self.assertEqual([], handler.get_tasks())


if __name__ == "__main__":
    unittest.main()
