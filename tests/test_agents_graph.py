from datetime import datetime

from app.agents.graph import registration_graph
from app.core.schemas import Level, RegistrationRequest


def test_graph_returns_eligible_for_seed_candidate(connection) -> None:
    connection.execute("INSERT INTO candidates VALUES ('C-GRAPH','Graph','IN','Yes',NULL,NULL,'dataset','now')")
    row = connection.execute("SELECT * FROM candidates WHERE candidate_id='C-GRAPH'").fetchone()
    result = registration_graph.invoke({"candidate_row": row, "attempts": [], "request": RegistrationRequest(candidate_id="C-GRAPH", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 7, 1))})["result"]
    assert result.decision.value == "eligible"
