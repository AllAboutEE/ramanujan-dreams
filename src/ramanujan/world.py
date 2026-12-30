"""The simulated clock and the historical facts for each date."""

from datetime import date, timedelta

DEFAULT_PLACE = "home_madras"


def next_date(config, days):
    """The date to simulate next, or None when the story has reached its end."""
    if not days:
        return config["start_date"]
    latest = date.fromisoformat(days[-1]["date"])
    if latest >= config["end_date"]:
        return None
    # The last step is shortened so the story ends on its final date.
    return min(latest + timedelta(days=config["days_per_run"]), config["end_date"])


def setting(timeline, day, step):
    period = next(p for p in timeline["periods"] if p["start"] <= day <= p["end"])
    recent = [e["text"] for e in timeline["events"] if day - timedelta(days=step) < e["date"] <= day]
    return {"period": period["name"], "places": period["places"], "people": period["people"],
            "facts": period["facts"], "events": recent}


def keep_in_world(scene, places):
    """Correct a planned scene that does not fit the date."""
    fixed = dict(scene)
    if fixed["place"] not in places:
        fixed["place"] = places[0] if places else DEFAULT_PLACE
    if fixed["weather"] == "snow" and fixed["place"] not in ("cambridge_room", "trinity_court"):
        fixed["weather"] = "clear"
    return fixed
