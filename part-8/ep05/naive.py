"""Before conventions: two teams trace model calls with names they made up.
Token numbers are example values from the local stub's usage (stub.py)."""
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter)

provider = TracerProvider()
memory = InMemorySpanExporter()
provider.add_span_processor(SimpleSpanProcessor(memory))
tracer = provider.get_tracer("naive")

with tracer.start_as_current_span("llm") as s:          # team A
    s.set_attributes({"model": "example-model", "tokens": 233})
with tracer.start_as_current_span("call_claude") as s:  # team B
    s.set_attributes({"llm.model_name": "example-model",
                      "usage_total": 187})
a, b = memory.get_finished_spans()
