"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Uses an in-memory exporter (no backend)."""
import code, io, sys, contextlib

SETUP = '''
import random, time, json
random.seed(3)
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.propagate import inject, extract
mem = InMemorySpanExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(mem))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("helper")
'''

SCENES = {
 "first": [
  'start = tracer.start_as_current_span',
  'with start("POST /ask"):\n    time.sleep(0.2)',
  's = mem.get_finished_spans()[0]',
  's.name, s.parent',
  'f"{s.context.trace_id:032x}"',
  'round((s.end_time - s.start_time) / 1e6)',
 ],
 "nest": [
  'mem.clear()',
  'with start("POST /ask"):\n    with start("retrieve"):\n        time.sleep(0.1)\n    with start("model call 1"):\n        time.sleep(0.05)',
  'spans = mem.get_finished_spans()',
  '[s.name for s in spans]',
  'len({s.context.trace_id for s in spans})',
  'root = spans[-1]',
  'spans[0].parent == root.context',
 ],
 "attrs": [
  'mem.clear()',
  'with start("model call 1") as span:\n    span.set_attribute("model.stub", True)\n    span.set_attribute("stop_reason", "tool_use")',
  'dict(mem.get_finished_spans()[0].attributes)',
 ],
 "found": [
  'from glob import glob',
  'from tree import load, ms',
  'spans = load(glob("run1/*.jsonl"))',
  'by = {s["name"]: s for s in spans}',
  'slow = ms(by["load index"])',
  'total = ms(by["POST /ask"])',
  'slow, total',
  'round(100 * slow / total)',
  'a = by["score pages"]["attributes"]',
  'a["help.ids"]',
  'a["help.archived"]',
 ],
 "inject": [
  'mem.clear()',
  'headers = {}',
  'with start("retrieve") as span:\n    inject(headers)',
  'print(headers["traceparent"])',
  'f"{span.context.span_id:016x}"',
 ],
 "extract": [
  'ctx = extract(headers)',
  'with start("POST /search", context=ctx) as s:\n    pass',
  's.context.trace_id == span.context.trace_id',
  's.parent.span_id == span.context.span_id',
  's.parent.is_remote',
 ],
}

con = code.InteractiveConsole({})
for line in SETUP.strip().splitlines():
    con.push(line)
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
