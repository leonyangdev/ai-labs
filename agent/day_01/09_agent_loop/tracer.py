import json
import time
import uuid

from dataclasses import dataclass, field, asdict

@dataclass
class Span:

    step: int

    span_type: str

    name: str

    duration_ms: float

    success: bool

    input_data: dict | None = None

    output_data: dict | None = None

    input_tokens: int = 0

    output_tokens: int = 0


@dataclass
class AgentTracer:

    trace_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )

    spans: list[Span] = field(
        default_factory=list
    )

    start_time: float = field(
        default_factory=time.perf_counter
    )

    def add_span(self, span: Span):
        self.spans.append(span)

    def summary(self):
        llm_spans = [
            s for s in self.spans
            if s.span_type == "llm"
        ]

        tool_spans = [
            s for s in self.spans
            if s.span_type == "tool"
        ]

        input_tokens = sum(
            s.input_tokens for s in llm_spans
        )

        output_tokens = sum(
            s.output_tokens for s in llm_spans
        )

        return {
            "trace_id": self.trace_id,

            "llm_calls": len(llm_spans),

            "tool_calls": len(tool_spans),

            "failed_spans": sum(
                1 for s in self.spans
                if not s.success
            ),

            "input_tokens": input_tokens,

            "output_tokens": output_tokens,

            "total_tokens": input_tokens + output_tokens,

            "duration_ms": round(
                (time.perf_counter() - self.start_time) * 1000,
                2
            )
        }

    def print_trace(self):
        data = {
            "summary": self.summary(),
            "spans": [
                asdict(span)
                for span in self.spans
            ]
        }

        print(
            json.dumps(
                data,
                ensure_ascii=False,
                indent=4
            )
        )
