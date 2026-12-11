import os
import hmac
import hashlib
import json
import logging

# Configure debugging
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(levelname)s] %(message)s"
)


# In production, keep this secret on the server.
#SCORE_SECRET = os.environ.get("SCORE_SECRET")
SCORE_SECRET = "yeti-loves-round-numbers";

if not SCORE_SECRET:
    raise RuntimeError("Set SCORE_SECRET environment variable")


def verify_score(final_score, supplied_signature):
    """
    Verify a score signature using the same input format
    as the JavaScript implementation.
    """

    logging.debug("Starting score verification")

    # JavaScript: String(finalScore)
    message = str(final_score).encode("utf-8")
    key = SCORE_SECRET.encode("utf-8")

    logging.debug("Score: %s", final_score)
    logging.debug("Message bytes: %s", message.hex())
    logging.debug("Message length: %d", len(message))
    logging.debug("Key length: %d", len(key))
    logging.debug("Algorithm: HMAC-SHA256")

    # Compute expected signature
    expected = hmac.new(
        key,
        message,
        hashlib.sha256
    ).hexdigest()

    logging.debug("Expected signature length: %d", len(expected))
    logging.debug("Supplied signature length: %d",
                  len(supplied_signature))

    # Validate hexadecimal format
    try:
        bytes.fromhex(supplied_signature)
    except ValueError:
        logging.error("Invalid hexadecimal signature")
        return False

    # Constant-time signature comparison
    valid = hmac.compare_digest(
        expected.lower(),
        supplied_signature.lower()
    )

    logging.debug("Signature verification: %s", valid)

    return valid


def verify_request(request_body):
    """
    Validate the JSON request structure and signature.
    """

    try:
        data = json.loads(request_body)

        if not isinstance(data, dict):
            return False

        score = data["score"]
        signature = data["sig"]

        # Reject booleans, strings and negative scores.
        if type(score) is not int or score < 0:
            logging.warning("Invalid score type or value")
            return False

        if not isinstance(signature, str):
            return False

        if len(signature) != 64:
            return False

        return verify_score(score, signature)

    except (ValueError, KeyError, TypeError) as exc:
        logging.error("Request validation failed: %s", exc)
        return False


if __name__ == "__main__":
    print("Yeti Score Signature Verifier")
    print("--------------------------------")

    score = input("Score: ")
    signature = input("Signature: ")

    try:
        score = int(score)
        result = verify_score(score, signature)

        print("\nVerification result:", result)

    except ValueError:
        print("Invalid score")

