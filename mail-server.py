#!/usr/bin/python3

import argparse
import asyncio
import os
from datetime import datetime

from aiosmtpd.controller import Controller


# ============================================================
# SMTP Handler
# ============================================================

class Handler:

    def __init__(self, save_dir="mail"):
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)

    async def handle_DATA(self, server, session, envelope):

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        print("\n" + "=" * 70)
        print("[+] SMTP MESSAGE RECEIVED")
        print("=" * 70)

        print(f"Peer    : {session.peer}")
        print(f"From    : {envelope.mail_from}")
        print(f"To      : {envelope.rcpt_tos}")

        content = envelope.content.decode(
            "utf-8",
            errors="replace"
        )

        print("-" * 70)
        print(content)
        print("-" * 70)

        # ----------------------------------------------------
        # Save complete email
        # ----------------------------------------------------

        filename = f"{timestamp}.eml"
        filepath = os.path.join(self.save_dir, filename)

        with open(filepath, "wb") as f:
            f.write(envelope.content)

        print(f"[+] Saved: {filepath}")

        # ----------------------------------------------------
        # Return SMTP success
        # ----------------------------------------------------

        return "250 Message accepted"


# ============================================================
# Argument parsing
# ============================================================

def parse_args():

    parser = argparse.ArgumentParser(
        description="Fake SMTP server for normal testing / TryHackMe / CTF labs"
    )

    parser.add_argument(
        "--mode",
        choices=["normal", "thm"],
        default="normal",
        help="Server mode: normal or thm"
    )

    parser.add_argument(
        "--bind",
        default=None,
        help="IP address to bind to"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="SMTP listening port"
    )

    parser.add_argument(
        "--save-dir",
        default="mail",
        help="Directory where received emails are saved"
    )

    return parser.parse_args()


# ============================================================
# Main
# ============================================================

def main():

    args = parse_args()

    # --------------------------------------------------------
    # NORMAL MODE
    # --------------------------------------------------------

    if args.mode == "normal":

        hostname = args.bind or "127.0.0.1"
        port = args.port or 2525

        print("""
============================================================
                 NORMAL SMTP MODE
============================================================
This mode is intended for local testing.

Default:
    Bind : 127.0.0.1
    Port : 2525
============================================================
""")

    # --------------------------------------------------------
    # THM / CTF MODE
    # --------------------------------------------------------

    else:

        hostname = args.bind or "0.0.0.0"
        port = args.port or 2525

        print("""
============================================================
                  THM / CTF SMTP MODE
============================================================
This mode listens on all interfaces.

Default:
    Bind : 0.0.0.0
    Port : 2525

Useful when the target needs to connect back to
your VPN/lab machine.
============================================================
""")

    # --------------------------------------------------------
    # Start SMTP server
    # --------------------------------------------------------

    handler = Handler(save_dir=args.save_dir)

    controller = Controller(
        handler,
        hostname=hostname,
        port=port
    )

    controller.start()

    print(f"[+] SMTP server started")
    print(f"[+] Listening on {hostname}:{port}")
    print(f"[+] Saving mail to: {args.save_dir}/")
    print("[+] Waiting for incoming mail...")
    print("[+] Press CTRL+C to stop")
    print()

    try:

        asyncio.get_event_loop().run_forever()

    except KeyboardInterrupt:

        print("\n[-] Stopping SMTP server...")
        controller.stop()
        print("[+] Server stopped")


if __name__ == "__main__":
    main()

