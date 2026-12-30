"""A tiny span recorder in the shape of plan/tracing.yaml (Part 8 ep 3 used OpenTelemetry; episode 8 can
swap this for it). One trace per task; spans: task > model_call / tool_call / confirm."""
import contextlib, hashlib, json, time

class Trace:
    def __init__(self, task_id):
        self.task_id, self.spans, self._stack = task_id, [], []
    @contextlib.contextmanager
    def span(self, name, **attrs):
        s = {"task": self.task_id, "span": name, "id": len(self.spans) + 1,
             "parent": self._stack[-1]["id"] if self._stack else None, **attrs}
        self.spans.append(s); self._stack.append(s)
        t0 = time.perf_counter()
        try:
            yield s
        finally:
            s["ms"] = round((time.perf_counter() - t0) * 1000, 2)
            self._stack.pop()
    def tool(self, call, name, args):
        """Run one tool inside a tool_call span. Records args, ok/error, result size and hash (not the text)."""
        with self.span("tool_call", tool=name, args=args) as s:
            out = call(name, args)
            raw = json.dumps(out, sort_keys=True)
            s.update(ok="error" not in out if isinstance(out, dict) else True, result_chars=len(raw),
                     result_sha=hashlib.sha256(raw.encode()).hexdigest()[:12])
            return out
    def tools_called(self): return [s["tool"] for s in self.spans if s["span"] == "tool_call"]
