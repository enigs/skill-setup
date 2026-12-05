#!/usr/bin/env python3
"""Supervise evidence-gated Codex iterations without relying on Stop hooks."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid

RULES = """For every task provided:
1. Identify all requirements and acceptance criteria.
2. Implement each task completely.
3. Run relevant tests and validation.
4. Independently review the implementation.
5. Score completion against the acceptance criteria.
6. Identify and fix every failed criterion.
7. Repeat implementation, testing, and review.
8. Never mark a task complete without evidence.
9. Check for regressions across previously completed tasks.
10. Stop only when every criterion passes.

If progress stalls, report the blocker rather than falsely declaring completion.
Maintain a persistent checklist and validation report.
"""


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.replace(path)


def object_schema(properties):
    return {"type": "object", "properties": properties,
            "required": list(properties), "additionalProperties": False}


def report_schema(criteria):
    evidence = object_schema({"path": {"type": "string"}, "sha256": {"type": "string"}})
    check = object_schema({"id": {"type": "string", "enum": [c["id"] for c in criteria]},
                           "passed": {"type": "boolean"}, "details": {"type": "string"},
                           "evidence": {"type": "array", "items": evidence}})
    return object_schema({"score": {"type": "integer", "minimum": 0, "maximum": 100},
                          "blocker": {"type": "string"},
                          "criteria": {"type": "array", "items": check}})


def validate_report(report, criteria, roots):
    if not isinstance(report, dict):
        raise ValueError("Validator output must be an object")
    rows = report.get("criteria")
    expected = {c["id"] for c in criteria}
    if not isinstance(rows, list) or len(rows) != len(expected):
        raise ValueError("Validator omitted or duplicated criteria")
    if {r.get("id") for r in rows if isinstance(r, dict)} != expected:
        raise ValueError("Validator changed the acceptance criteria")
    for row in rows:
        if type(row.get("passed")) is not bool or not str(row.get("details", "")).strip():
            raise ValueError("Each criterion needs a boolean result and review details")
        evidence = row.get("evidence")
        if not isinstance(evidence, list) or (row["passed"] and not evidence):
            raise ValueError("Passed criterion has no evidence")
        for item in evidence:
            path = Path(item["path"])
            if not path.is_absolute():
                path = roots[0] / path
            path = path.resolve()
            if not any(path.is_relative_to(root) for root in roots):
                raise ValueError("Evidence is outside the authorized working directories")
            if not path.is_file() or digest(path) != item["sha256"]:
                raise ValueError(f"Missing or changed evidence: {path}")
    score = int(100 * sum(r["passed"] for r in rows) / len(rows))
    if type(report.get("score")) is not int or report["score"] != score:
        raise ValueError("Score does not match the complete acceptance checklist")
    if not isinstance(report.get("blocker"), str):
        raise ValueError("Validator must explicitly state whether progress is blocked")
    return score == 100 and not report["blocker"].strip()


class Paused(Exception):
    pass


def stop_process(process):
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()


def invoke(args, run, iteration_dir, role, prompt, schema):
    if args.interrupted or (run / "PAUSE").exists() or args.off_file.exists():
        raise Paused("Owner pause or interrupt received")
    schema_path = iteration_dir / f"{role}-schema.json"
    output = iteration_dir / f"{role}.json"
    write_json(schema_path, schema)
    (iteration_dir / f"{role}-prompt.md").write_text(prompt)
    command = [args.codex, "-a", "never", "exec", "--skip-git-repo-check",
               "--model", args.model,
               "--sandbox", "read-only" if role == "validator" else "workspace-write",
               "--cd", str(args.cwd), "--json", "--output-schema", str(schema_path),
               "--output-last-message", str(output)]
    if role == "worker":
        for directory in [run, *args.add_dir]:
            if not directory.is_relative_to(args.cwd):
                command.extend(["--add-dir", str(directory)])
    command.append("-")
    # This supervisor owns continuation; avoid a second Ralph loop inside each child.
    env = dict(os.environ, RALPH_CODEX_CHILD="1", RALPH_STATE=str(run / "child-hook-state"))
    with (iteration_dir / f"{role}-events.jsonl").open("w") as out, \
            (iteration_dir / f"{role}-stderr.log").open("w") as err:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=out, stderr=err,
                                   env=env, start_new_session=True, text=True)
        try:
            process.stdin.write(prompt)
            process.stdin.close()
            deadline = time.monotonic() + args.timeout
            while True:
                if args.interrupted or (run / "PAUSE").exists() or args.off_file.exists():
                    raise Paused("Owner pause or interrupt received")
                if process.poll() is not None:
                    break
                if time.monotonic() >= deadline:
                    raise RuntimeError(f"{role} exceeded {args.timeout} seconds")
                time.sleep(0.2)
        finally:
            stop_process(process)
    if process.returncode:
        raise RuntimeError(f"{role} exited {process.returncode}; inspect {role}-stderr.log")
    if not output.is_file():
        raise RuntimeError(f"{role} produced no structured handoff")
    return json.loads(output.read_text())


def persist(run, state, criteria):
    write_json(run / "state.json", state)
    rows = {r["id"]: r for r in state.get("review", {}).get("criteria", [])}
    lines = ["# Persistent acceptance checklist", "", f"Status: {state['status']}",
             f"Iteration: {state['iteration']}", "", state.get("message", ""), ""]
    for criterion in criteria:
        row = rows.get(criterion["id"], {})
        # Retained passes are historical whenever a later iteration has not been reviewed.
        mark = "x" if state["status"] == "complete" and row.get("passed") else " "
        lines.append(f"- [{mark}] {criterion['id']}: {criterion['description']}")
    (run / "checklist.md").write_text("\n".join(lines) + "\n")
    report = ["# Persistent validation report", "", f"Status: {state['status']}",
              f"Iterations attempted: {state['iteration']}", "", state.get("message", ""), "",
              "Each iteration retains the independent validator response and process logs.",
              "Previous passes require revalidation after further implementation changes.", ""]
    for entry in state["history"]:
        report.append(f"- Iteration {entry['iteration']}: {entry['status']}, score {entry.get('score', 'unscored')}. "
                      f"{entry.get('message', '')} See iterations/{entry['directory']}/.")
    if rows:
        report.extend(["", "## Last independent review", ""])
        for row in rows.values():
            report.append(f"- {row['id']}: {'PASS' if row['passed'] else 'FAIL'}. {row['details']}")
            for item in row["evidence"]:
                report.append(f"  - {item['path']} (SHA-256 {item['sha256']})")
    (run / "validation-report.md").write_text("\n".join(report) + "\n")


def run_loop(args):
    run = args.run_dir
    run.mkdir(parents=True, exist_ok=True)
    with (run / "runner.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("This run already has an active supervisor")
        if not args.prompt_file or not args.criteria_file:
            raise ValueError("--prompt-file and --criteria-file are required to run")
        criteria = json.loads(args.criteria_file.read_text())
        if (not isinstance(criteria, list) or not criteria
                or any(not isinstance(c, dict) or not isinstance(c.get("id"), str)
                       or not c["id"].strip() or not isinstance(c.get("description"), str)
                       or not c["description"].strip() for c in criteria)
                or len({c["id"] for c in criteria}) != len(criteria)):
            raise ValueError("Criteria must be a nonempty list of unique id/description objects")
        prompt = args.prompt_file.read_text()
        loop_skill = Path(__file__).resolve().parents[1] / "SKILL.md"
        loop_instructions = loop_skill.read_text()
        if not args.model:
            raise ValueError("Choose an owner-approved model explicitly with --model before launching workers")
        config = {"prompt_sha256": digest(args.prompt_file), "criteria": criteria,
                  "cwd": str(args.cwd), "task": args.task,
                  "add_dir": [str(p) for p in args.add_dir], "model": args.model,
                  "loop_skill_sha256": digest(loop_skill)}
        state_path = run / "state.json"
        state = json.loads(state_path.read_text()) if state_path.exists() else {
            "status": "ready", "iteration": 0, "config": config, "history": []}
        if state["config"] != config:
            raise ValueError("Run inputs changed; use a new run directory to preserve the old evidence")
        (run / "task.md").write_text(prompt)
        write_json(run / "criteria.json", criteria)
        if args.resume:
            (run / "PAUSE").unlink(missing_ok=True)
        if args.off_file.exists() or (run / "PAUSE").exists():
            state.update(status="paused", message="Owner pause is active. No Codex child was launched.")
            persist(run, state, criteria)
            print(state["message"])
            return 3
        roots = [args.cwd, run, *args.add_dir]
        if state["status"] == "complete":
            try:
                if not validate_report(state["review"], criteria, roots):
                    raise ValueError("Previous review no longer establishes completion")
            except (OSError, ValueError, KeyError, TypeError) as error:
                state.update(status="error", message=f"Accepted evidence needs revalidation: {error}")
                persist(run, state, criteria)
                return 1
            print("Previously completed run has unchanged evidence")
            return 0
        if state["status"] in {"blocked", "error", "paused", "running"} and not args.resume:
            raise ValueError("Run requires explicit --resume; inspect its validation report first")
        hooks = run / "child-hook-state"
        hooks.mkdir(exist_ok=True)
        (hooks / "OFF").touch()
        schema = report_schema(criteria)
        try:
            while state["iteration"] < args.max_iterations:
                state["iteration"] += 1
                name = f"{state['iteration']:03d}-{uuid.uuid4().hex[:8]}"
                iteration_dir = run / "iterations" / name
                iteration_dir.mkdir(parents=True)
                state.update(status="running", message="Implementation and independent review pending.")
                persist(run, state, criteria)
                context = (loop_instructions + "\n\n" + RULES + f"\nTask scope: {args.task or 'the supplied prompt'}\n"
                           f"Run directory: {run}\nAcceptance criteria: {run / 'criteria.json'}\n"
                           f"Persistent checklist: {run / 'checklist.md'}\n"
                           f"Validation report: {run / 'validation-report.md'}\n"
                           "Read prior reports and repair all failures. Never weaken criteria. "
                           "Do not spawn another runner or loop supervisor. Observe project permissions, "
                           "current owner scope, media cleanup and pause instructions.\n\n" + prompt)
                print(f"Iteration {state['iteration']}/{args.max_iterations}: worker", flush=True)
                worker = invoke(args, run, iteration_dir, "worker", context +
                                "\nImplement within this task scope. Save concrete test evidence. "
                                "Return summary and blocker (empty if none). A separate session reviews your work.",
                                object_schema({"summary": {"type": "string"}, "blocker": {"type": "string"}}))
                if not isinstance(worker.get("summary"), str) or not isinstance(worker.get("blocker"), str):
                    raise ValueError("Invalid worker handoff")
                if worker["blocker"].strip():
                    state.update(status="blocked", message=worker["blocker"])
                    state["history"].append({"iteration": state["iteration"], "directory": name,
                                             "status": "blocked", "message": worker["blocker"]})
                    persist(run, state, criteria)
                    return 2
                print(f"Iteration {state['iteration']}: independent validator", flush=True)
                review = invoke(args, run, iteration_dir, "validator", context +
                                f"\nWorker handoff: {iteration_dir / 'worker.json'}\n"
                                "You are a fresh independent reviewer. Inspect actual artifacts and relevant "
                                "tests, including previously passed criteria and regressions. Read-only review: "
                                "do not modify files, use mutating app tools, implement fixes or start workers. "
                                "Treat worker claims as unverified. Every criterion must appear exactly once. "
                                "For each pass provide actual evidence file paths and their SHA-256 hashes, "
                                "plus details of what you inspected. No evidence means fail. A log claiming a "
                                "test ran is not proof that visual animation was watched. Verify visual artifacts "
                                "and actual browser playback when required; mark unavailable checks failed. "
                                "Score is floor(100 * passed criteria / total criteria). Return blocker empty "
                                "unless a real blocker prevents progress. Do not emit a success promise.", schema)
                try:
                    complete = validate_report(review, criteria, roots)
                except (OSError, ValueError, KeyError, TypeError) as error:
                    # Invalid evidence is unfinished work, so feed it into the repair loop.
                    review = {"score": 0, "blocker": "", "criteria": [
                        {"id": c["id"], "passed": False,
                         "details": f"Independent report rejected: {error}", "evidence": []}
                        for c in criteria]}
                    complete = False
                state.update(review=review, status="complete" if complete else
                             ("blocked" if review["blocker"].strip() else "needs_work"),
                             message=review["blocker"] or ("All criteria independently passed with evidence."
                             if complete else "Failed criteria must be repaired before completion."))
                state["history"].append({"iteration": state["iteration"], "directory": name,
                                         "status": state["status"], "score": review["score"]})
                persist(run, state, criteria)
                if complete or state["status"] == "blocked":
                    return 0 if complete else 2
            state.update(status="capped", message="Iteration cap reached with unresolved criteria. Not complete.")
            persist(run, state, criteria)
            return 4
        except Paused as error:
            state.update(status="paused", message=str(error))
            persist(run, state, criteria)
            return 3
        except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
            state.update(status="error", message=str(error))
            persist(run, state, criteria)
            return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--criteria-file", type=Path)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    parser.add_argument("--add-dir", type=Path, action="append", default=[])
    parser.add_argument("--task", default="")
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--model", help="explicit owner-approved native Codex model")
    parser.add_argument("--max-iterations", type=int, default=12)
    parser.add_argument("--timeout", type=float, default=1800)
    parser.add_argument("--off-file", type=Path, default=Path.home() / ".local/state/ralph/OFF")
    control = parser.add_mutually_exclusive_group()
    control.add_argument("--status", action="store_true")
    control.add_argument("--pause", action="store_true")
    control.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.max_iterations < 1 or args.timeout <= 0:
        parser.error("Iteration cap and timeout must be positive")
    if os.environ.get("RALPH_CODEX_CHILD") and not (args.status or args.pause):
        parser.error("Nested loop supervisors are prohibited")
    for field in ("cwd", "run_dir", "off_file", "prompt_file", "criteria_file"):
        if getattr(args, field):
            setattr(args, field, getattr(args, field).resolve())
    args.add_dir = [p.resolve() for p in args.add_dir]
    args.interrupted = False
    def interrupt(_signum, _frame):
        args.interrupted = True
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)
    # Controls must work while another process holds the supervisor lock.
    if args.pause:
        args.run_dir.mkdir(parents=True, exist_ok=True)
        (args.run_dir / "PAUSE").touch()
        print("Pause requested")
        return 0
    if args.status:
        path = args.run_dir / "state.json"
        print(path.read_text() if path.exists() else '{"status":"not_started"}')
        return 0
    try:
        return run_loop(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
