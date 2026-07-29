def fnv32(text):
    h = 0x811c9dc5
    for byte in text.encode():
        h ^= byte
        h = (h * 0x01000193) & 0xFFFFFFFF
    return hex(h)

FEATURE_NAMES = [
    'credit_duii',        # collides with pref_yqtzeh - THE VULNERABILITY
    'months_employed',
    'loan_default_flag',
    'num_late_payments',
    'debt_to_income'
]

FEATURE_ORDER = [fnv32(f) for f in FEATURE_NAMES]
