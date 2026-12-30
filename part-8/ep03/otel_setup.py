"""One TracerProvider per service. Spans go to a local file, one JSON
object per line (ConsoleSpanExporter writing to a file): no backend."""
import json, random
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor, ConsoleSpanExporter)


def one_line(span):
    return json.dumps(json.loads(span.to_json())) + "\n"


def setup(service, path, seed):
    random.seed(seed)   # RandomIdGenerator uses random: fixed ids per run
    res = Resource.create({"service.name": service})
    provider = TracerProvider(resource=res)
    out = open(path, "a")
    exp = ConsoleSpanExporter(out=out, formatter=one_line)
    provider.add_span_processor(SimpleSpanProcessor(exp))
    trace.set_tracer_provider(provider)
    return trace.get_tracer(service)
