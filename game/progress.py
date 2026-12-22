import json
import os


SAVE_FILE = "career_progress.json"


def load_progress():

    if not os.path.exists(SAVE_FILE):
        return {"missions": {}}

    try:
        with open(SAVE_FILE, "r") as file:
            data = json.load(file)

        if "missions" not in data:
            return {"missions": {}}

        return data

    except (json.JSONDecodeError, OSError):
        return {"missions": {}}


def save_mission_result(mission_id, stars, waiting_time):

    data = load_progress()

    old_result = data["missions"].get(
        mission_id,
        {"stars": 0, "best_waiting": None}
    )

    best_stars = max(old_result["stars"], stars)

    old_waiting = old_result["best_waiting"]

    if old_waiting is None:
        best_waiting = waiting_time
    else:
        best_waiting = min(old_waiting, waiting_time)

    data["missions"][mission_id] = {
        "stars": best_stars,
        "best_waiting": round(best_waiting, 2)
    }

    with open(SAVE_FILE, "w") as file:
        json.dump(data, file, indent=4)


def get_mission_stars(mission_id):

    data = load_progress()

    result = data["missions"].get(mission_id, {})

    return result.get("stars", 0)


def is_mission_unlocked(index):

    if index == 0:
        return True

    previous_mission_id = None

    from game.missions import MISSIONS

    previous_mission_id = MISSIONS[index - 1]["id"]

    return get_mission_stars(previous_mission_id) > 0