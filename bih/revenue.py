"""Scenario calculations, not actual sales or verified paid positions."""
from decimal import Decimal, ROUND_HALF_UP

def amount(value):
    n = Decimal(str(value))
    if not n.is_finite() or n < 0:
        raise ValueError("Expected finite nonnegative amount")
    return n

def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected nonnegative integer count")
    return Decimal(value)

def activity_estimate(candidate_lines, league_share, league_session_fee,
                      games_per_session, recreational_game_fee):
    lines = count(candidate_lines)
    share = amount(league_share)
    games = count(games_per_session)
    if share > 1 or games == 0:
        raise ValueError("Invalid share or session length")
    league = lines * share * amount(league_session_fee) / games
    recreational = lines * (1-share) * amount(recreational_game_fee)
    return {"league_revenue": money(league),
            "recreational_revenue": money(recreational),
            "total_revenue": money(league+recreational),
            "basis": "activity_scenario", "actual_revenue": False}

def contractual_estimate(paid_positions, session_fee):
    return {"total_revenue": money(count(paid_positions)*amount(session_fee)),
            "basis": "assumed_paid_positions", "actual_revenue": False}

def period_estimates(rows, league_share, complimentary_share, league_fee, games, recreational_fee):
    """Expected fractional activity mix; no per-period integer rounding of free games."""
    share = amount(league_share)
    free = amount(complimentary_share)
    sessions = count(games)
    lf, rf = amount(league_fee), amount(recreational_fee)
    if share > 1 or free > 1 or sessions == 0:
        raise ValueError("Invalid scenario assumptions")
    result = []
    for row in rows:
        lines = count(row["candidate_lines"])
        paid = lines * (1-free)
        league = paid * share * lf / sessions
        rec = paid * (1-share) * rf
        result.append(dict(row, league_revenue=money(league),
                           recreational_revenue=money(rec),
                           total_revenue=money(league+rec),
                           revenue_per_game=money((league+rec)/lines) if lines else None,
                           expected_complimentary_games=lines*free,
                           actual_revenue=False, basis="activity_scenario"))
    return result
