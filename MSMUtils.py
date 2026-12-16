from typing_extensions import TYPE_CHECKING
from .options import *

if TYPE_CHECKING:
    from . import MSMWorld


courts_by_sport = {
    "Basketball": [
        "Mario Stadium", "Koopa Troopa Beach", "Peach's Castle", "DK Dock",
        "Luigi's Mansion", "Western Junction", "Daisy Garden", "Wario Factory",
        "Bowser Jr. Blvd.", "Bowser's Castle", "Ghoulish Galleon", "Star Ship"
    ],
    "Dodgeball": [
        "Mario Stadium", "Koopa Troopa Beach", "Peach's Castle", "DK Dock",
        "Toad Park", "Western Junction", "Daisy Garden", "Wario Factory",
        "Bowser's Castle", "Waluigi Pinball", "Ghoulish Galleon", "Star Ship"
    ],
    "Volleyball": [
        "Mario Stadium", "Koopa Troopa Beach", "Peach's Castle", "DK Dock",
        "Luigi's Mansion", "Western Junction", "Wario Factory", "Bowser Jr. Blvd.",
        "Bowser's Castle", "Waluigi Pinball", "Ghoulish Galleon", "Star Ship"
    ],
    "Hockey": [
        "Mario Stadium", "Koopa Troopa Beach", "Peach's Castle", "Toad Park",
        "Western Junction", "Daisy Garden", "Wario Factory", "Bowser Jr. Blvd.",
        "Bowser's Castle", "Waluigi Pinball", "Ghoulish Galleon", "Star Ship"
    ]
}

courts_list = ["Mario Stadium", "Koopa Troopa Beach", "Toad Park", "DK Dock", "Peach's Castle", "Daisy Garden",
               "Luigi's Mansion", "Wario Factory", "Bowser Jr. Blvd.", "Bowser's Castle", "Waluigi Pinball",
               "Western Junction", "Ghoulish Galleon", "Star Ship"]

def find_num_exhibition_locs(enabled_sports, ex_type, exhibition_difficulty):
    """Return the number of exhibition checks that this configuration creates.

    Sports Mix is a selectable sport but has no exhibition locations. Counting
    the generated names rather than applying a formula prevents it (and any
    future non-exhibition sport) from inflating the Exhibition Tour goal.
    """
    return len(generate_exhibition_locations(enabled_sports, ex_type, exhibition_difficulty))


def generate_exhibition_locations(sports, ex_type, difficulties):
    locations = []

    for diff in difficulties:
        if ex_type == ExhibitionType.option_all_sports:
            for sport in sports:
                if sport != "Sports Mix":
                    courts = courts_by_sport.get(sport, [])

                    for court in courts:
                        locations.append(f"{sport} Ex: Beat {court} ({diff})")
        else:
            # Universal exhibitions still need at least one main sport to play.
            # Sports Mix by itself cannot satisfy the exhibition rule.
            if any(sport in courts_by_sport for sport in sports):
                for court in get_universal_exhibition_courts(sports):
                    locations.append(f"Exhibition: Beat {court} ({diff})")

    return locations


def get_enabled_sport_courts(enabled_sports):
    enabled_courts = set()

    for sport in enabled_sports:
        if sport != "Sports Mix":
            enabled_courts.update(courts_by_sport[sport])

    enabled_courts.add("Behemoth Stage")

    return enabled_courts


def get_progressive_court_count(enabled_sports):
    """How many Progressive Courts create_courts makes."""
    return len(get_enabled_sport_courts(enabled_sports))


def get_progressive_cup_count(enabled_sports, hard_enabled):
    """How many Progressive Cups create_cups makes (3, +3 for Hard, +3 for Sports Mix)."""
    count = 3
    if hard_enabled:
        count += 3
    if "Sports Mix" in enabled_sports:
        count += 3
    return count


def get_universal_exhibition_courts(enabled_sports):
    """Courts Universal exhibitions can use, only ones the enabled sports can unlock."""
    reachable = get_enabled_sport_courts(enabled_sports)
    return [court for court in courts_list if court in reachable]

class DevException(Exception):
    pass