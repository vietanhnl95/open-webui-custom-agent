"""
Minimal OpenAI-compatible API for Strands agents.

To add a new model, import your agent factory and register it in AGENTS:

    from my_module import create_my_agent
    AGENTS["my-model"] = create_my_agent()
"""

import json
import logging
import time
import uuid
from typing import Any, AsyncGenerator, List

import mlflow
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from exceptions import HandoffRequired
from agents.handoff_demo_agent import create_handoff_agent
from agents.analytic_agent import create_analytic_agent

# ---------------------------------------------------------------------------
# MLflow tracing
# ---------------------------------------------------------------------------

mlflow.set_tracking_uri("http://localhost:5001")
mlflow.set_experiment("strands-agent-api")
mlflow.strands.autolog()

# ---------------------------------------------------------------------------
# Agent registry  {model_id: strands_agent_instance}
# ---------------------------------------------------------------------------
# To add a new agent, import its factory and register it here:
#
#   from my_module import create_my_agent
#   AGENTS["my-model"] = create_my_agent()
# ---------------------------------------------------------------------------

AGENTS: dict[str, Any] = {
    "handoff-demo": create_handoff_agent(),
    "analytic-agent": create_analytic_agent(),
}

DEFAULT_MODEL = next(iter(AGENTS), "handoff-demo")

# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class Message(BaseModel):
    role: str
    content: str


class Choice(BaseModel):
    index: int
    message: Message
    finish_reason: str


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Choice]
    usage: Usage
    # Present only when finish_reason is "handoff"; contains the question for the user.
    handoff_question: str | None = None


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Strands Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _last_user_message(messages: list) -> str:
    return next(
        (m["content"] for m in reversed(messages) if m["role"] == "user"),
        "Hello!",
    )


def _usage(agent) -> Usage:
    acc = agent.metrics.accumulated_usage if hasattr(agent, "metrics") else {}
    return Usage(
        prompt_tokens=acc.get("inputTokens", 0),
        completion_tokens=acc.get("outputTokens", 0),
        total_tokens=acc.get("totalTokens", 0),
    )


async def _stream(agent, message: str) -> AsyncGenerator[str, None]:
    async for event in agent.stream_async(message):
        if "data" in event:
            yield event["data"]
        elif "contentBlockStop" in event.get("event", {}):
            yield "\n"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/v1/models")
async def list_models():
    return {
        "object": "list",
        "data": [{"id": mid, "object": "model"} for mid in AGENTS],
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    model_id = body.get("model", DEFAULT_MODEL)
    messages = body.get("messages", [])
    stream = body.get("stream", False)

    if model_id not in AGENTS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown model '{model_id}'. Available: {', '.join(AGENTS)}",
        )

    agent = AGENTS[model_id]
    user_message = _last_user_message(messages)
    request_id = f"chatcmpl-{uuid.uuid4().hex}"
    created_ts = int(time.time())

    # --- Streaming ---
    if stream:
        async def generate_stream():
            try:
                async for chunk in _stream(agent, user_message):
                    yield f"data: {json.dumps({
                        'id': request_id,
                        'object': 'chat.completion.chunk',
                        'created': created_ts,
                        'model': model_id,
                        'choices': [{'index': 0, 'delta': {'content': str(chunk)}, 'finish_reason': None}],
                    })}\n\n"

                yield f"data: {json.dumps({
                    'id': request_id,
                    'object': 'chat.completion.chunk',
                    'created': created_ts,
                    'model': model_id,
                    'choices': [{'index': 0, 'delta': {}, 'finish_reason': 'stop'}],
                    'usage': _usage(agent).model_dump(),
                })}\n\n"
                yield "data: [DONE]\n\n"

            except HandoffRequired as e:
                # Agent needs user input — stream the question then signal handoff.
                yield f"data: {json.dumps({
                    'id': request_id,
                    'object': 'chat.completion.chunk',
                    'created': created_ts,
                    'model': model_id,
                    'choices': [{'index': 0, 'delta': {'content': e.question}, 'finish_reason': None}],
                })}\n\n"
                yield f"data: {json.dumps({
                    'id': request_id,
                    'object': 'chat.completion.chunk',
                    'created': created_ts,
                    'model': model_id,
                    'choices': [{'index': 0, 'delta': {}, 'finish_reason': 'handoff'}],
                    'handoff_question': e.question,
                    'usage': _usage(agent).model_dump(),
                })}\n\n"
                yield "data: [DONE]\n\n"

            except Exception as e:
                logging.exception("Streaming error: model=%s", model_id)
                yield f"data: {json.dumps({'error': {'message': str(e), 'type': 'agent_error'}})}\n\n"

        return StreamingResponse(generate_stream(), media_type="text/event-stream")

    # --- Non-streaming ---
    try:
        result = agent(user_message)
        return ChatCompletionResponse(
            id=request_id,
            created=created_ts,
            model=model_id,
            choices=[Choice(index=0, message=Message(role="assistant", content=str(result)), finish_reason="stop")],
            usage=_usage(agent),
        )
    except HandoffRequired as e:
        # Agent needs user input — return the question with finish_reason "handoff".
        return ChatCompletionResponse(
            id=request_id,
            created=created_ts,
            model=model_id,
            choices=[Choice(index=0, message=Message(role="assistant", content=e.question), finish_reason="handoff")],
            usage=_usage(agent),
            handoff_question=e.question,
        )
    except Exception as e:
        logging.exception("Agent error: model=%s", model_id)
        raise HTTPException(status_code=500, detail=str(e))
