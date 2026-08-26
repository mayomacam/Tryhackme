import base64
import io
import re
import requests
import pytesseract

from PIL import Image
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from sympy import sympify

import cv2
import numpy as np
import pytesseract

from PIL import Image
from sympy import sympify

"""
pip install requests beautifulsoup4 pillow pytesseract sympy
sudo apt install tesseract-ocr

"""
TARGET = "http://10.48.143.133"
LOGIN_URL = f"{TARGET}/login"

HEADERS = {
    "Cache-Control": "max-age=0",
    "Accept-Language": "en-GB,en;q=0.9",
    "Origin": TARGET,
    "Content-Type": "application/x-www-form-urlencoded",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/145.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
    "Referer": LOGIN_URL,
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}


# ------------------------------------------------------------
# DEBUG HELPERS
# ------------------------------------------------------------

def debug_request(method, url, headers, data=None):
    print("\n" + "=" * 70)
    print("[REQUEST]")
    print("=" * 70)

    print(f"Method : {method}")
    print(f"URL    : {url}")

    print("\nHeaders:")
    for key, value in headers.items():
        print(f"  {key}: {value}")

    if data is not None:
        print("\nPOST parameters:")

        for key, value in data.items():
            # Don't hide values while debugging your CTF.
            print(f"  {key} = {value}")


def debug_response(response):
    print("\n" + "=" * 70)
    print("[RESPONSE]")
    print("=" * 70)

    print(f"Status       : {response.status_code}")
    print(f"URL          : {response.url}")
    print(f"Reason       : {response.reason}")
    print(f"Content-Type : {response.headers.get('Content-Type')}")
    print(f"Content-Length: {response.headers.get('Content-Length')}")
    print(f"Location     : {response.headers.get('Location')}")

    print("\nResponse headers:")

    for key, value in response.headers.items():
        print(f"  {key}: {value}")

    print("\nCookies:")

    for key, value in response.cookies.items():
        print(f"  {key} = {value}")

    print("\nResponse body:")

    body = response.text
"""
    if len(body) > 5000:
        print(body[:5000])
        print("\n... [body truncated] ...")
    else:
        print(body)
"""

# ------------------------------------------------------------
# CAPTCHA
# ------------------------------------------------------------

def extract_data_image(src):
    """
    Decode:

        data:image/png;base64,...

    """

    if not src.startswith("data:image/"):
        return None

    try:
        header, encoded = src.split(",", 1)

        print(f"[CAPTCHA] Header: {header}")
        print(f"[CAPTCHA] Base64 length: {len(encoded)}")

        return base64.b64decode(encoded)

    except Exception as e:
        print(f"[-] Base64 decode error: {e}")
        return None


def preprocess_captcha(image):
    """
    Generate several OCR-friendly versions of the CAPTCHA.
    """

    # PIL -> numpy
    img = np.array(image)

    print(f"[CAPTCHA] Original shape: {img.shape}")

    # RGBA -> RGB
    if len(img.shape) == 3 and img.shape[2] == 4:
        img = cv2.cvtColor(
            img,
            cv2.COLOR_RGBA2RGB
        )

    # RGB -> grayscale
    gray = cv2.cvtColor(
        img,
        cv2.COLOR_RGB2GRAY
    )

    # Upscale small CAPTCHA.
    scale = 4

    enlarged = cv2.resize(
        gray,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC
    )

    # Slight blur to remove compression/noise.
    blurred = cv2.GaussianBlur(
        enlarged,
        (3, 3),
        0
    )

    variants = []

    # Original grayscale.
    variants.append(
        ("gray", enlarged)
    )

    # Otsu threshold.
    _, otsu = cv2.threshold(
        blurred,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    variants.append(
        ("otsu", otsu)
    )

    # Inverted Otsu.
    _, otsu_inv = cv2.threshold(
        blurred,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    variants.append(
        ("otsu-inverted", otsu_inv)
    )

    # Adaptive threshold.
    adaptive = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        5
    )

    variants.append(
        ("adaptive", adaptive)
    )

    return variants


def solve_math(text):
    text = text.strip()

    replacements = {
        "×": "*",
        "x": "*",
        "X": "*",
        "÷": "/",
        "−": "-",
        "–": "-",
        "—": "-",
        "|": "1",
        "I": "1",
        "l": "1",
        "O": "0",
        "o": "0",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    expression = re.sub(
        r"[^0-9+\-*/().]",
        "",
        text
    )

    if not re.search(r"[+\-*/]", expression):
        return None

    try:
        result = sympify(expression)

        if result.is_number:
            return str(int(result))

    except Exception:
        pass

    return None


def ocr_captcha(image):
    """
    Run several OCR passes instead of relying on one
    pytesseract configuration.
    """

    variants = preprocess_captcha(image)

    psm_modes = [
        6,
        7,
        8,
        10,
        11,
        13,
    ]

    results = []

    for name, variant in variants:

        filename = f"/tmp/captcha_{name}.png"

        cv2.imwrite(
            filename,
            variant
        )

        print(
            f"[CAPTCHA] Saved preprocessing: "
            f"{filename}"
        )

        for psm in psm_modes:

            config = f"--psm {psm}"

            try:
                text = pytesseract.image_to_string(
                    variant,
                    config=config
                ).strip()

            except Exception as e:
                print(
                    f"[-] OCR error "
                    f"{name}/psm{psm}: {e}"
                )
                continue

            if text:

                print(
                    f"[OCR] {name:15} "
                    f"PSM={psm:<2} "
                    f"=> {text!r}"
                )

                results.append(text)

    return results


def detect_shapes(image):
    """
    Try to identify simple graphical CAPTCHA shapes.

    This is useful when the CAPTCHA contains things such as:

        circle
        triangle
        square
    """

    img = np.array(image)

    if len(img.shape) == 3 and img.shape[2] == 4:
        img = cv2.cvtColor(
            img,
            cv2.COLOR_RGBA2RGB
        )

    gray = cv2.cvtColor(
        img,
        cv2.COLOR_RGB2GRAY
    )

    gray = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    edges = cv2.Canny(
        gray,
        50,
        150
    )

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    detected = []

    for contour in contours:

        area = cv2.contourArea(contour)

        # Ignore tiny noise.
        if area < 30:
            continue

        perimeter = cv2.arcLength(
            contour,
            True
        )

        approximation = cv2.approxPolyDP(
            contour,
            0.04 * perimeter,
            True
        )

        vertices = len(approximation)

        if vertices == 3:
            shape = "triangle"

        elif vertices == 4:

            x, y, w, h = cv2.boundingRect(
                approximation
            )

            ratio = w / float(h)

            if 0.8 <= ratio <= 1.2:
                shape = "square"
            else:
                shape = "rectangle"

        else:

            # Circularity:
            #
            # 4*pi*area / perimeter^2
            #
            # Circle approaches 1.

            if perimeter == 0:
                continue

            circularity = (
                4 * np.pi * area
                / (perimeter * perimeter)
            )

            if circularity > 0.70:
                shape = "circle"
            else:
                continue

        detected.append(
            (shape, area, vertices)
        )

    return detected


def solve_captcha_html(html):
    """
    Find an embedded CAPTCHA image and attempt
    OCR + shape recognition.
    """

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    captcha_src = None

    for img in soup.find_all("img"):

        src = img.get("src", "")

        if src.startswith("data:image/"):

            captcha_src = src

            print(
                "[+] Found embedded CAPTCHA image"
            )

            break

    if not captcha_src:
        print(
            "[-] No embedded CAPTCHA image found"
        )

        return None

    image_data = extract_data_image(
        captcha_src
    )

    if not image_data:
        return None

    try:

        image = Image.open(
            io.BytesIO(image_data)
        )

        print(
            f"[CAPTCHA] Format : {image.format}"
        )

        print(
            f"[CAPTCHA] Size   : {image.size}"
        )

        print(
            f"[CAPTCHA] Mode   : {image.mode}"
        )

        # Save original image.
        image.save(
            "/tmp/captcha_original.png"
        )

        print(
            "[CAPTCHA] Original saved to "
            "/tmp/captcha_original.png"
        )

    except Exception as e:

        print(
            f"[-] Could not decode image: {e}"
        )

        return None

    # --------------------------------------------------------
    # OCR
    # --------------------------------------------------------

    print("\n[CAPTCHA OCR]")

    results = ocr_captcha(image)

    print(
        f"\n[CAPTCHA] OCR produced "
        f"{len(results)} result(s)"
    )

    # Try every OCR result as arithmetic.
    for text in results:

        answer = solve_math(text)

        if answer is not None:

            print(
                f"[+] Math CAPTCHA: "
                f"{text!r} -> {answer}"
            )

            return answer

    # Shape words directly recognized by OCR.
    for text in results:

        match = re.search(
            r"\b("
            r"circle|"
            r"triangle|"
            r"square|"
            r"rectangle|"
            r"star|"
            r"diamond"
            r")\b",
            text,
            re.IGNORECASE
        )

        if match:

            answer = match.group(1).lower()

            print(
                f"[+] Shape CAPTCHA: "
                f"{answer}"
            )

            return answer

    # --------------------------------------------------------
    # COMPUTER VISION SHAPE DETECTION
    # --------------------------------------------------------

    print("\n[CAPTCHA SHAPE DETECTION]")

    shapes = detect_shapes(image)

    for shape, area, vertices in shapes:

        print(
            f"  [+] {shape:<10} "
            f"area={area:.1f} "
            f"vertices={vertices}"
        )

    if len(shapes) == 1:

        answer = shapes[0][0]

        print(
            f"[+] Single shape detected: "
            f"{answer}"
        )

        return answer

    print(
        "[-] CAPTCHA could not be confidently "
        "interpreted"
    )

    return None

# ------------------------------------------------------------
# SINGLE LOGIN DEBUG TEST
# ------------------------------------------------------------

def test_login(username, password):

    session = requests.Session()

    session.headers.update(HEADERS)

    print("\n" + "#" * 70)
    print("# INITIAL LOGIN REQUEST")
    print("#" * 70)

    data = {
        "username": username,
        "password": password,
    }

    debug_request(
        "POST",
        LOGIN_URL,
        HEADERS,
        data
    )

    try:

        response = session.post(
            LOGIN_URL,
            data=data,
            allow_redirects=False,
            timeout=10,
        )

    except requests.RequestException as e:

        print(f"[-] Request failed: {e}")

        return

    debug_response(response)

    # --------------------------------------------------------
    # REDIRECT
    # --------------------------------------------------------

    location = response.headers.get("Location")

    if response.status_code in (
        301,
        302,
        303,
        307,
        308,
    ):

        print("\n[REDIRECT DEBUG]")

        print(f"Status   : {response.status_code}")
        print(f"Location : {location}")

        if location:
            absolute_location = urljoin(
                LOGIN_URL,
                location
            )

            print(
                f"Absolute : {absolute_location}"
            )

    # --------------------------------------------------------
    # CAPTCHA DETECTION
    # --------------------------------------------------------

    body_lower = response.text.lower()

    captcha_words = [
        "captcha",
        "verification",
        "verify you are human",
        "security check",
        "challenge",
    ]

    captcha_detected = any(
        word in body_lower
        for word in captcha_words
    )

    print("\n[CAPTCHA DETECTION]")
    print(f"Detected: {captcha_detected}")

    if not captcha_detected:
        print("[+] No CAPTCHA detected")

        return

    print("[+] CAPTCHA detected")

    captcha_answer = solve_captcha_html(response.text)

    if captcha_answer is None:
        print("[-] CAPTCHA could not be solved")

        return

    # --------------------------------------------------------
    # SECOND REQUEST
    # --------------------------------------------------------

    captcha_data = {
        "username": username,
        "password": password,
        "captcha": captcha_answer,
    }

    print("\n" + "#" * 70)
    print("# CAPTCHA LOGIN REQUEST")
    print("#" * 70)

    debug_request(
        "POST",
        LOGIN_URL,
        HEADERS,
        captcha_data
    )

    try:

        captcha_response = session.post(
            LOGIN_URL,
            data=captcha_data,
            allow_redirects=False,
            timeout=10,
        )

    except requests.RequestException as e:

        print(
            f"[-] CAPTCHA request failed: {e}"
        )

        return

    debug_response(captcha_response)


# ------------------------------------------------------------
# TEST
# ------------------------------------------------------------

if __name__ == "__main__":

    # Test ONE pair while debugging.
    #
    # Change these to your CTF credentials.

    username = "test"
    password = "12"

    test_login(
        username,
        password
    )
