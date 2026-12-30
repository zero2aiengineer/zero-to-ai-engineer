"""Tracing for the agent (episode 8): every span is a real OpenTelemetry span (opentelemetry-sdk, as in
Part 8, Production #3), written as one JSON object per line. One trace per task; spans nest
task > model_call / tool_call / confirm / blocked, as plan/tracing.yaml says.
AgentTrace keeps the plain span list of research/trace.py too, so research/score.py grades the agent
with the same code as the baseline. Kept: ids, counts, timings, decisions. Not kept: invoice text
(a hash and a length instead)."""
import contextlib, json, random
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.trace import Status, StatusCode
from .trace import Trace

KEEP = ("name", "context", "parent_id", "start_time", "end_time", "status", "attributes")


class JsonlExporter(SpanExporter):
    """Write each finished span as one line, keeping the OpenTelemetry span fields only."""
    def __init__(self, path):
        self.out = open(path, "w")
    def export(self, spans):
        for s in spans:
            d = json.loads(s.to_json())
            d = {k: d[k] for k in KEEP}
            d["context"] = {k: d["context"][k] for k in ("trace_id", "span_id")}
            self.out.write(json.dumps(d, separators=(",", ":")) + "\n")
        self.out.flush()
        return SpanExportResult.SUCCESS
    def shutdown(self):
        self.out.close()


def setup(path, seed=8):
    random.seed(seed)                      # the SDK's id generator uses random: same ids each run
    provider = TracerProvider(resource=Resource.create({"service.name": "research-agent"}))
    provider.add_span_processor(SimpleSpanProcessor(JsonlExporter(path)))
    return provider, provider.get_tracer("research-agent")


def flat(v):
    """OpenTelemetry attribute values must be str, bool, int, float or lists of them."""
    return v if isinstance(v, (str, bool, int, float)) else json.dumps(v, sort_keys=True)


class AgentTrace(Trace):
    def __init__(self, task_id, tracer=None):
        super().__init__(task_id)
        self.tracer = tracer
        self._otel = []
    @contextlib.contextmanager
    def span(self, name, **attrs):
        if self.tracer is None:
            with super().span(name, **attrs) as s:
                yield s
            return
        with self.tracer.start_as_current_span(name) as o, super().span(name, **attrs) as s:
            try:
                yield s
            finally:
                o.set_attribute("task", self.task_id)
                for k, v in s.items():
                    if k not in ("task", "span", "id", "parent", "ms") and v is not None:
                        o.set_attribute(k, flat(v))
                o.set_status(Status(StatusCode.ERROR if s.get("ok") is False else StatusCode.OK))
