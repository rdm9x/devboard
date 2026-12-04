"""E2E тест workspace + лендинг pipeline (задача a797075f455d).

Покрываемый сценарий:
1. Owner создаёт задачу: «Сделать простой лендинг про outdoor billboards» (marketing).
2. Управляющий заводит проект `landing-outdoor-test` (ADR-013: артефакты живут в проекте).
3. Управляющий → cross-task для marketing-lead, привязанная к проекту.
4. marketing-lead → копирайтер пишет `copy.md` + register_task_artifact.
5. marketing-lead → бренд-менеджер проверяет → comments.
6. marketing-lead → cross-task для dev-lead (тот же проект).
7. dev-lead → frontend пишет `index.html` + register_task_artifact.
8. dev-lead reviews.
9. Owner: открывает задачу → видит бейдж «📎 N» с артефактами.

Пути артефактов нормализуются tools.register_task_artifact в
`workspace/<PRJ-code>-<slug>/<department>/<task_id>/<file>`.
"""

from __future__ import annotations

from pathlib import Path

from devboard_tasks import db, tools


def _prefix(project: dict, task: dict) -> str:
    dept = task.get("department_id") or "general"
    return f"workspace/{project['code']}-{project['slug']}/{dept}/{task['id']}/"


def _task_in_project(db_path: Path, project: dict, **kwargs) -> dict:
    task = db.insert_task(db_path, **kwargs)
    db.link_task_to_project(db_path, task["id"], project["id"])
    return db.get_task(db_path, task["id"])


def test_workspace_pipeline_e2e_local(tmp_path: Path) -> None:
    """E2E smoke-тест локально (без дашборда): задачи → проект → артефакты → счётчик."""
    db_path = tmp_path / "tasks.db"
    db.init_db(db_path)
    try:
        db.create_department(db_path, dept_id="marketing", name="Marketing")
    except Exception:
        pass  # отдел мог быть создан миграцией init_db

    # Шаг 1: owner создаёт задачу
    parent_task = db.insert_task(
        db_path,
        title="Сделать простой лендинг про outdoor billboards",
        description="Создать лендинг страницу с информацией о рекламных конструкциях.",
        department_id="marketing",
        priority="P1",
    )
    parent_task_id = parent_task["id"]
    assert parent_task["title"] == "Сделать простой лендинг про outdoor billboards"

    # Шаг 2: проект
    project = db.create_project(db_path, slug="landing-outdoor-test", title="Лендинг outdoor")

    # Шаг 3: cross-task для marketing-lead
    marketing_task = _task_in_project(
        db_path,
        project,
        title="[marketing-lead] Координировать лендинг landing-outdoor-test",
        description="copy.md (копирайтер), review (бренд-менеджер), передать dev.",
        parent_id=parent_task_id,
        assignee="marketing-lead",
        department_id="marketing",
        priority="P1",
    )

    # Шаг 4: копирайтер пишет copy.md (в tmp, не в рабочий workspace/ репо)
    project_dir = tmp_path / "workspace" / "landing-outdoor-test"
    project_dir.mkdir(parents=True)
    copy_file = project_dir / "copy.md"
    copy_file.write_text("# Рекламные конструкции\n\nEmail: info@example.com\n", encoding="utf-8")

    copy_artifact = tools.register_task_artifact(
        task_id=marketing_task["id"], file_path="copy.md", kind="copytext", db_path=db_path,
    )
    assert copy_artifact["статус"] == "ok", copy_artifact
    assert copy_artifact["file_path"] == _prefix(project, marketing_task) + "copy.md"

    # Шаг 5: бренд-менеджер
    db.add_comment(db_path, task_id=marketing_task["id"], author="brand-manager",
                   text="Проверил копирайт. Передаём разработке.")

    # Шаг 6: cross-task для dev-lead
    dev_task = _task_in_project(
        db_path,
        project,
        title="[dev-lead] Разработать лендинг landing-outdoor-test",
        description="HTML/CSS лендинга на основе copy.md.",
        parent_id=parent_task_id,
        assignee="dev-lead",
        priority="P1",
    )

    # Шаг 7: frontend пишет index.html
    html_file = project_dir / "index.html"
    html_file.write_text("<!DOCTYPE html><html><body><h1>Demo</h1></body></html>", encoding="utf-8")
    html_artifact = tools.register_task_artifact(
        task_id=dev_task["id"], file_path="index.html", kind="html", db_path=db_path,
    )
    assert html_artifact["статус"] == "ok", html_artifact

    # Шаг 8: review
    db.add_comment(db_path, task_id=dev_task["id"], author="dev-lead", text="Код готов.")

    # Шаг 9: owner видит артефакты по задачам
    marketing_artifacts = db.list_artifacts(db_path, marketing_task["id"])
    assert [a["id"] for a in marketing_artifacts] == [copy_artifact["artifact_id"]]
    dev_artifacts = db.list_artifacts(db_path, dev_task["id"])
    assert [a["id"] for a in dev_artifacts] == [html_artifact["artifact_id"]]

    html_from_db = db.get_artifact(db_path, html_artifact["artifact_id"])
    assert html_from_db["file_path"] == _prefix(project, dev_task) + "index.html"
    assert html_from_db["kind"] == "html"


def test_workspace_artifact_count_calculation(tmp_path: Path) -> None:
    """Счётчик артефактов растёт с каждой регистрацией."""
    db_path = tmp_path / "tasks.db"
    db.init_db(db_path)
    project = db.create_project(db_path, slug="count-test", title="Count")
    task = _task_in_project(db_path, project, title="Test artifact count")

    assert db.list_artifacts(db_path, task["id"]) == []
    for i, name in enumerate(["file1.txt", "file2.pdf"], start=1):
        res = tools.register_task_artifact(task_id=task["id"], file_path=name, db_path=db_path)
        assert res["статус"] == "ok", res
        assert len(db.list_artifacts(db_path, task["id"])) == i


def test_workspace_open_file_path_validation(tmp_path: Path) -> None:
    """Пути валидируются (security): абсолютные, `..` и чужие папки отвергаются."""
    db_path = tmp_path / "tasks.db"
    db.init_db(db_path)
    project = db.create_project(db_path, slug="path-test", title="Paths")
    task = _task_in_project(db_path, project, title="Test path validation")

    result = tools.register_task_artifact(task_id=task["id"], file_path="/etc/passwd",
                                          db_path=db_path)
    assert result["статус"] == "error"
    assert "относительным" in result["причина"]

    result = tools.register_task_artifact(task_id=task["id"],
                                          file_path="workspace/../../../etc/passwd",
                                          db_path=db_path)
    assert result["статус"] == "error"
    assert ".." in result["причина"]

    result = tools.register_task_artifact(task_id=task["id"],
                                          file_path="workspace/other-project/safe.txt",
                                          db_path=db_path)
    assert result["статус"] == "error"

    result = tools.register_task_artifact(task_id=task["id"],
                                          file_path=_prefix(project, task) + "safe.txt",
                                          db_path=db_path)
    assert result["статус"] == "ok", result
