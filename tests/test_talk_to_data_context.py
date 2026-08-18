from app.db.candidates_repo import create_candidate
from app.talk_to_data.context import get_candidate, get_summary_stats, search_candidates


def test_whitelisted_context_lookups(connection) -> None:
    create_candidate(connection, {"candidate_id": "C-TALK", "name": "Talk", "country": "IN", "degree_or_experience": "Yes", "source": "dataset"})
    assert get_candidate(connection, "C-TALK")["name"] == "Talk"
    assert search_candidates(connection, "IN")[0]["candidate_id"] == "C-TALK"
    assert get_summary_stats(connection)["candidates"] == 1
