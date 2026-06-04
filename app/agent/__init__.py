"""LangGraph-based EXAP assessment agent."""


def build_graph():
    from app.agent.graph import build_graph as _build
    return _build()


def invoke_agent(message, session_id=None, existing_state=None):
    from app.agent.graph import invoke_agent as _invoke
    return _invoke(message, session_id, existing_state)
