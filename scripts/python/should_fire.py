tests = [
    ("#section2", "no", False),
    ("#<iframe src=""javascript:alert('xss')"">", "no", True),
    ("#price<100","no",False),
    ("#<iframe src=""javascript:alert('xss')"">","yes",False),
    ("#<IMG onerror=alert('hacked')"">", "no", True)
]

PATTERNS = ["<script", "<iframe", "<img", "javascript:"]

def should_fire(value, sanitized):
	if sanitized=="yes":
		return False
	return any(pattern in value.lower() for pattern in PATTERNS)

for value, sanitized, expected in tests:
    result = should_fire(value, sanitized)
    print(result == expected, value)
