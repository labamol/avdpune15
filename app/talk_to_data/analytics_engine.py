from __future__ import annotations

import re
import sqlite3
from app.core.reviewer_service import get_dashboard_stats, lookup_candidate


def answer_data_question(connection: sqlite3.Connection, question: str, candidate_focus_id: str | None = None) -> str:
    q = question.lower().strip()
    
    # 1. SPECIFIC COUNTRY INQUIRY (e.g. India, USA, Canada, UAE, Germany, UK, etc.)
    all_countries_db = connection.execute(
        "SELECT DISTINCT country FROM candidates WHERE country IS NOT NULL AND country != ''"
    ).fetchall()
    
    country_synonyms = {
        "usa": "USA", "us": "USA", "united states": "USA", "america": "USA",
        "uk": "United Kingdom", "united kingdom": "United Kingdom", "britain": "United Kingdom",
        "uae": "UAE", "emirates": "UAE", "dubai": "UAE",
        "hk": "Hong Kong", "hong kong": "Hong Kong", "india": "India", "canada": "Canada",
        "germany": "Germany", "brazil": "Brazil", "singapore": "Singapore",
        "south africa": "South Africa", "australia": "Australia",
    }
    
    matched_country = None
    # Check known synonyms and word boundaries
    for syn, official in country_synonyms.items():
        if re.search(r'\b' + re.escape(syn) + r'\b', q):
            matched_country = official
            break
            
    if not matched_country:
        for row in all_countries_db:
            c_name = row["country"]
            if re.search(r'\b' + re.escape(c_name.lower()) + r'\b', q):
                matched_country = c_name
                break

    if matched_country:
        tot_row = connection.execute(
            "SELECT COUNT(DISTINCT candidate_id) FROM candidates WHERE LOWER(country) = LOWER(?)",
            (matched_country,)
        ).fetchone()
        tot = tot_row[0] if tot_row else 0

        reg_row = connection.execute(
            """
            SELECT COUNT(DISTINCT c.candidate_id)
            FROM candidates c
            JOIN registration_requests r ON c.candidate_id = r.candidate_id
            WHERE LOWER(c.country) = LOWER(?)
            """,
            (matched_country,)
        ).fetchone()
        reg = reg_row[0] if reg_row else 0

        dec_stats = connection.execute(
            """
            SELECT 
                SUM(CASE WHEN d.decision = 'eligible' THEN 1 ELSE 0 END) as el,
                SUM(CASE WHEN d.decision = 'ineligible' THEN 1 ELSE 0 END) as inel,
                SUM(CASE WHEN d.decision = 'eligible' THEN d.final_fee_cents ELSE 0 END) as rev
            FROM (
                SELECT candidate_id, decision, final_fee_cents,
                       ROW_NUMBER() OVER (PARTITION BY candidate_id ORDER BY id DESC) as rn
                FROM decisions_audit
            ) d
            JOIN candidates c ON d.candidate_id = c.candidate_id
            WHERE d.rn = 1 AND LOWER(c.country) = LOWER(?)
            """,
            (matched_country,)
        ).fetchone()

        el = dec_stats["el"] or 0
        inel = dec_stats["inel"] or 0
        rev = (dec_stats["rev"] or 0) / 100.0

        level_dist = connection.execute(
            """
            SELECT r.requested_level, COUNT(DISTINCT c.candidate_id) as cnt
            FROM candidates c
            JOIN registration_requests r ON c.candidate_id = r.candidate_id
            WHERE LOWER(c.country) = LOWER(?)
            GROUP BY r.requested_level
            """,
            (matched_country,)
        ).fetchall()
        lvl_str = ", ".join([f"{r['requested_level']}: {r['cnt']}" for r in level_dist]) if level_dist else "None registered"

        sample_cands = connection.execute(
            """
            SELECT c.candidate_id, c.name, r.requested_level
            FROM candidates c
            LEFT JOIN registration_requests r ON c.candidate_id = r.candidate_id
            WHERE LOWER(c.country) = LOWER(?)
            GROUP BY c.candidate_id
            LIMIT 5
            """,
            (matched_country,)
        ).fetchall()
        sample_str = "; ".join([f"{r['candidate_id']} ({r['name']} - {r['requested_level'] or 'No Reg'})" for r in sample_cands])

        return (
            f"**Candidate Statistics for {matched_country}**:\n"
            f"- Total Candidates: **{tot}**\n"
            f"- Registered Candidates: **{reg}** ({lvl_str})\n"
            f"- Eligible Candidates: **{el}**\n"
            f"- Ineligible Candidates: **{inel}**\n"
            f"- Expected Revenue: **${rev:,.2f}**\n"
            f"- Sample Candidates: {sample_str}"
        )

    # 2. CANDIDATE ID SPECIFIC INQUIRY (Explicit Candidate ID in query, or pronoun with focus ID)
    cid_match = re.search(r'\b(c\d{4})\b', q, re.IGNORECASE)
    target_cid = None
    if cid_match:
        target_cid = cid_match.group(1).upper()
    elif candidate_focus_id and any(kw in q for kw in ["this candidate", "the candidate", "he", "she", "they", "their status", "his fee", "her decision", candidate_focus_id.lower()]):
        target_cid = candidate_focus_id

    if target_cid:
        data = lookup_candidate(connection, target_cid)
        if data:
            c = data["candidate"]
            reg = data.get("registration_request")
            dec = data.get("decision", {})
            atts = data.get("attempt_history", [])

            lines = [
                f"**Candidate Summary for {c['candidate_id']} ({c['name']})**:",
                f"- Country: {c['country']}",
                f"- Degree or Equivalent Experience: {'Yes' if c['degree_or_experience'] else 'No'}",
                f"- Profile Source: {c['source']}",
            ]
            if reg:
                lines.append(f"- Registration: {reg['requested_level']} for {reg['exam_window']} (Registered on {str(reg['registration_timestamp'])[:10]})")
                if reg.get("waiver_code"):
                    lines.append(f"- Waiver Code Applied: {reg['waiver_code']}")
            else:
                lines.append("- Registration: No active registration on file")

            lines.append(f"- Decision: {str(dec.get('decision', 'N/A')).replace('_', ' ').title()}")
            lines.append(f"- Reason Codes: {', '.join(dec.get('reason_codes', []))}")
            lines.append(f"- Fee Tier: {str(dec.get('fee_tier', 'N/A')).replace('_', ' ').title()}")
            lines.append(f"- Final Fee: ${float(dec.get('final_fee', 0)):,.2f}")

            if atts:
                att_strs = [f"{a['level']} on {str(a['exam_date'])[:10]} ({a['result']})" for a in atts]
                lines.append(f"- Previous Attempt History: {'; '.join(att_strs)}")
            else:
                lines.append("- Previous Attempt History: None recorded")

            return "\n".join(lines)
        else:
            return f"Candidate {target_cid} was not found in the database."

    # 3. GENERAL / AGGREGATE DATASET STATS
    stats = get_dashboard_stats(connection)

    # Revenue
    if any(kw in q for kw in ["revenue", "expected revenue", "money", "total fee", "amount", "financial"]):
        return (
            f"**Expected Revenue Summary**:\n"
            f"- Total Estimated Revenue: **${stats['total_expected_revenue']:,.2f}**\n"
            f"- Total Eligible Registrations: {stats['eligible_count']} candidates\n"
            f"- Fee Tier Breakdown: Early ({stats['fee_tier_counts']['Early']}), Standard ({stats['fee_tier_counts']['Standard']}), Late ({stats['fee_tier_counts']['Late']})"
        )

    # Eligibility & Decisions
    if any(kw in q for kw in ["eligible", "eligibility", "ineligible", "decision", "rejection", "rejected", "passed", "failed"]):
        return (
            f"**Eligibility & Decision Breakdown**:\n"
            f"- Total Candidates: {stats['total_candidates']}\n"
            f"- Total Registered: {stats['total_registered']}\n"
            f"- Eligible Candidates: **{stats['eligible_count']}** ({stats['eligibility_rate_pct']}% of registrations)\n"
            f"- Ineligible Candidates: **{stats['ineligible_count']}**\n"
            f"- Unregistered Candidates: **{stats['not_registered']}**"
        )

    # Fee Tiers
    if any(kw in q for kw in ["tier", "early", "standard", "late", "deadline"]):
        tiers = stats["fee_tier_counts"]
        return (
            f"**Registration Fee Tier Breakdown**:\n"
            f"- Early Tier ($900): **{tiers['Early']}** candidates (registered on or before July 15, 2026)\n"
            f"- Standard Tier ($1,200): **{tiers['Standard']}** candidates (July 16 – September 15, 2026)\n"
            f"- Late Tier ($1,500): **{tiers['Late']}** candidates (September 16 – October 15, 2026)"
        )

    # Exam Levels
    if any(kw in q for kw in ["level", "level i", "level ii", "level iii", "level 1", "level 2", "level 3"]):
        lvls = stats["level_counts"]
        return (
            f"**Exam Level Distribution**:\n"
            f"- Level I: **{lvls['Level I']}** requests\n"
            f"- Level II: **{lvls['Level II']}** requests\n"
            f"- Level III: **{lvls['Level III']}** requests"
        )

    # Countries Ranking
    if any(kw in q for kw in ["country", "countries", "location", "nation", "geographic"]):
        top_c = [f"{country}: {cnt}" for country, cnt in list(stats["top_countries"].items())]
        return f"**Countries by Candidate Count**:\n" + "\n".join(f"- {tc}" for tc in top_c)

    # Waivers
    if any(kw in q for kw in ["waiver", "discount", "scholar25", "partner100", "scholar", "partner"]):
        waiver_rows = connection.execute(
            """
            SELECT r.waiver_codes, COUNT(*) as cnt
            FROM registration_requests r
            WHERE r.waiver_codes IS NOT NULL AND r.waiver_codes != ''
            GROUP BY r.waiver_codes
            """
        ).fetchall()
        w_breakdown = ", ".join([f"{r['waiver_codes']}: {r['cnt']}" for r in waiver_rows]) if waiver_rows else "None"
        return f"**Waiver Codes Overview**:\n- Breakdown: **{w_breakdown}**\n- Discount rules: SCHOLAR25 gives 25% off; PARTNER100 gives $100 off."

    # Degree / Prerequisites
    if any(kw in q for kw in ["degree", "experience", "prerequisite"]):
        deg_stats = connection.execute(
            """
            SELECT 
                SUM(CASE WHEN degree_or_experience IN (1, '1', 'Yes', 'yes', 'True', 'true') THEN 1 ELSE 0 END) as with_degree,
                SUM(CASE WHEN degree_or_experience IN (0, '0', 'No', 'no', 'False', 'false') THEN 1 ELSE 0 END) as without_degree
            FROM candidates
            """
        ).fetchone()
        return (
            f"**Degree & Experience Prerequisite Summary**:\n"
            f"- Candidates with Degree / Equivalent Experience: **{deg_stats['with_degree']}**\n"
            f"- Candidates without Degree / Experience: **{deg_stats['without_degree']}** (Ineligible for Level I under CFA requirements)"
        )

    # Overall Summary Fallback
    return (
        f"**CFA Registration Dataset Intelligence**:\n"
        f"- Total Candidates: **{stats['total_candidates']}** (including {stats['new_ui_candidates']} registered via portal UI)\n"
        f"- Total Registered: **{stats['total_registered']}** candidates\n"
        f"- Eligible: **{stats['eligible_count']}** ({stats['eligibility_rate_pct']}%)\n"
        f"- Ineligible: **{stats['ineligible_count']}**\n"
        f"- Total Expected Revenue: **${stats['total_expected_revenue']:,.2f}**\n"
        f"- Fee Tiers: Early ({stats['fee_tier_counts']['Early']}), Standard ({stats['fee_tier_counts']['Standard']}), Late ({stats['fee_tier_counts']['Late']})\n"
        f"- Levels: Level I ({stats['level_counts']['Level I']}), Level II ({stats['level_counts']['Level II']}), Level III ({stats['level_counts']['Level III']})\n\n"
        f"You can ask about:\n"
        f"- Specific countries: 'How many candidates from India?' or 'Candidates from Canada'\n"
        f"- Candidates: 'Tell me about candidate C0001'\n"
        f"- Revenue & Tiers: 'What is total expected revenue?' or 'Show fee tiers'\n"
        f"- Rules: 'Explain eligibility rules and deadlines'"
    )
