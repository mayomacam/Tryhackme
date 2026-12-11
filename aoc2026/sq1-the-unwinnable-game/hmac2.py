
import hashlib
import hmac
import logging
import re

logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(message)s"
)

REFERENCE_SIGNATURES = {
    1: "6c80b5b94729b9c623a81d75daa98d98460f155f2e1d7d68441784c0f9fbb7d4",
    0: "fa06b55f46d580d41bd0076a7ee6c5809e9b71d1f91cd9a2b22ba1dc0ddbd49d"
}


def generate_signature(secret, score):
    key = secret.encode("utf-8")
    message = str(score).encode("utf-8")

    signature = hmac.new(
        key,
        message,
        hashlib.sha256
    ).hexdigest()

    logging.debug("Key length: %d bytes", len(key))
    logging.debug("Message: %r", message)
    logging.debug("Message hex: %s", message.hex())
    logging.debug("Digest algorithm: SHA256")
    logging.debug("Generated signature: %s", signature)

    return signature


def estimate(secret, score):
    signature = generate_signature(secret, score)

    print("\n========== ESTIMATE ==========")
    print("Score:", score)
    print("Signature:", signature)
    print("Signature length:", len(signature), "characters")

    reference = REFERENCE_SIGNATURES.get(score)

    if reference:
        matches = hmac.compare_digest(signature, reference)

        print("Reference comparison:",
              "MATCH" if matches else "NO MATCH")

    print("==============================")

    return signature


def verify(secret, score, supplied_signature):
    expected = generate_signature(secret, score)

    valid_format = (
        isinstance(supplied_signature, str)
        and re.fullmatch(r"[0-9a-fA-F]{64}", supplied_signature)
    )

    if not valid_format:
        print("[ERROR] Invalid signature format")
        return False

    result = hmac.compare_digest(
        expected,
        supplied_signature.lower()
    )

    print("\nVerification:", "VALID" if result else "INVALID")
    return result


def main():
    print("=" * 45)
    print("     YETI HMAC-SHA256 TOOL")
    print("=" * 45)

    secret = input("\nEnter secret key: ")

    if not secret:
        print("Secret key cannot be empty")
        return

    print("\nSelect operation:")
    print("1. Estimate signature for a score")
    print("2. Generate signatures for multiple scores")
    print("3. Verify a signature")
    print("4. Compare against reference outputs")

    choice = input("\nChoice: ").strip()

    if choice == "1":
        score = int(input("Enter score: "))
        estimate(secret, score)

    elif choice == "2":
        start = int(input("Starting score: "))
        end = int(input("Ending score: "))

        if end < start or end - start > 10000:
            print("Invalid score range")
            return

        for score in range(start, end + 1):
            estimate(secret, score)

    elif choice == "3":
        score = int(input("Enter score: "))
        signature = input("Enter signature: ")
        verify(secret, score, signature)

    elif choice == "4":
        print("\nReference comparison results:")

        for score, reference in REFERENCE_SIGNATURES.items():
            generated = generate_signature(secret, score)

            matches = hmac.compare_digest(
                generated,
                reference
            )

            print(f"\nScore: {score}")
            print("Generated:", generated)
            print("Reference:", reference)
            print("Result:", "MATCH" if matches else "NO MATCH")

    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
