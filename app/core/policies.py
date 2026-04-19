from textwrap import dedent

POLICY_DEFINITIONS = [
    {
        "id": "P-001",
        "name": "Data Protection and Breach Notification",
        "description": (
            "Contract must require protection of personal/business data, encryption at rest/in transit, "
            "and breach notification within 72 hours."
        ),
        "severity": "high",
    },
    {
        "id": "P-002",
        "name": "Confidentiality Obligation",
        "description": (
            "Contract should include confidentiality/NDA obligations that survive termination for at least 3 years."
        ),
        "severity": "medium",
    },
    {
        "id": "P-003",
        "name": "Liability Cap",
        "description": "Unlimited liability should be flagged unless explicitly justified for narrow categories.",
        "severity": "high",
    },
    {
        "id": "P-004",
        "name": "Termination Rights",
        "description": (
            "Contract should allow termination for cause and preferably convenience with <=30 days notice."
        ),
        "severity": "medium",
    },
    {
        "id": "P-005",
        "name": "Governing Law and Dispute Resolution",
        "description": "Contract should clearly define governing law and dispute resolution mechanism.",
        "severity": "low",
    },
]


def policies_as_markdown() -> str:
    rows = []
    for policy in POLICY_DEFINITIONS:
        rows.append(
            dedent(
                f"""
                - {policy['id']}: {policy['name']} (severity: {policy['severity']})
                  Requirement: {policy['description']}
                """
            ).strip()
        )
    return "\n".join(rows)
