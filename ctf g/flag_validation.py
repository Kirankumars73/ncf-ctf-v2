import hmac
import json
import os


CHALLENGE_IDS = {
    "challenge1", "challenge2", "challenge3",
    "challenge4", "challenge5", "challenge6",
}


def load_challenge_flags():
    raw_flags = os.environ.get("CHALLENGE_FLAGS")
    if not raw_flags:
        return None

    try:
        flags = json.loads(raw_flags)
    except json.JSONDecodeError:
        return None

    if not isinstance(flags, dict) or any(
        not isinstance(flags.get(challenge), str) or not flags[challenge]
        for challenge in CHALLENGE_IDS
    ):
        return None
    return flags


def verify_flag(challenge, submitted_flag):
    if challenge not in CHALLENGE_IDS or not isinstance(submitted_flag, str):
        return False

    flags = load_challenge_flags()
    if flags is None:
        return None

    return hmac.compare_digest(
        flags[challenge].strip().casefold(), submitted_flag.strip().casefold()
    )