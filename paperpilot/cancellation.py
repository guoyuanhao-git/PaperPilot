"""Cooperative cancellation for paper Q&A and reading report tasks."""
import contextvars
import os
from contextlib import contextmanager
import queue
import subprocess
import tempfile
import threading
import time

CURRENT = contextvars.ContextVar('paperpilot_cancel', default=None)


class Cancelled(ValueError):
    pass


class Control:
    def __init__(self):
        self.event = threading.Event()
        self.committed = False  # Protected by service.SAVE_LOCK.
        self.lock = threading.Lock()
        self.closers = set()

    def check(self):
        if self.event.is_set():
            raise Cancelled('已停止回答')

    def cancel(self):
        self.event.set()
        with self.lock:
            for close in self.closers:
                threading.Thread(target=_close, args=(close,), daemon=True).start()


def _close(close):
    try:
        close()
    except Exception:
        pass


def check():
    control = CURRENT.get()
    if control:
        control.check()


@contextmanager
def response_connection(response):
    control = CURRENT.get()
    if not control:
        yield
        return
    close = response.close
    with control.lock:
        control.check()
        control.closers.add(close)
    try:
        yield
    finally:
        with control.lock:
            control.closers.discard(close)


def http_call(call):
    control = CURRENT.get()
    if not control:
        return call()
    control.check()
    # urllib cannot cancel DNS/connect synchronously. Free the task worker at
    # once; close the response when available and discard any late result.
    results = queue.Queue(maxsize=1)
    context = contextvars.copy_context()
    def run():
        try:
            results.put((True, context.run(call)))
        except Exception as exc:
            results.put((False, exc))
    threading.Thread(target=run, daemon=True).start()
    while True:
        control.check()
        try:
            ok, value = results.get(timeout=.1)
        except queue.Empty:
            continue
        control.check()
        if ok:
            return value
        raise value


def run_process(command, *, env, input, timeout):
    control = CURRENT.get()
    if not control:
        return subprocess.run(command, env=env, input=input, text=True, capture_output=True, timeout=timeout)
    control.check()
    # Retrying communicate() with input=None can leave a partially written
    # stdin pipe open forever. Give the child complete UTF-8 input and EOF
    # independently of the short polls used for cancellation.
    with tempfile.TemporaryFile() as stdin:
        stdin.write(input.encode('utf-8'))
        stdin.seek(0)
        process = subprocess.Popen(command, env=env, text=True, stdin=stdin,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8')
        close_job = None
        deadline = time.monotonic() + timeout
        try:
            from .codex_runtime import process_job
            close_job = process_job(process)
            while True:
                control.check()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout)
                try:
                    stdout, stderr = process.communicate(timeout=min(.1, remaining))
                except subprocess.TimeoutExpired:
                    continue
                control.check()
                return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
        finally:
            if close_job:
                close_job()
            if process.poll() is None:
                process.terminate()
                try:
                    process.communicate(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()
