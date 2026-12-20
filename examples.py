"""Hand-written cases used by the tests and useful for a quick demo."""

EXAMPLES = {
    "supported": {
        "reference": "Customers may request a refund within 30 days of purchase.",
        "answer": "Customers can request a refund within 30 days.",
        "expected": "supported",
    },
    "unsupported": {
        "reference": "Standard shipping takes three to five business days.",
        "answer": "Every product includes a lifetime warranty.",
        "expected": "unsupported",
    },
    "partial": {
        "reference": "Support is available Monday through Friday.",
        "answer": "Support responds within 24 hours Monday through Friday.",
        "expected": "partial",
    },
    "contradicts": {
        "reference": "Returns are accepted within 14 days of delivery.",
        "answer": "Returns are accepted within 30 days of delivery.",
        "expected": "contradicts",
    },
}
