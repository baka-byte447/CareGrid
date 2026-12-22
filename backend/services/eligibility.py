"""Application scope for the bundled synthetic models and adult observations."""

AGE_GROUPS = ("18-35", "36-50", "51-65", "65+")
SPECIALTIES = ("General", "Cardiology", "Pulmonology", "Neurology", "Trauma")


def eligibility(age_group, specialty):
    reason = None
    if age_group not in AGE_GROUPS:
        reason = "unsupported_age_group"
    elif specialty not in SPECIALTIES:
        reason = "unsupported_specialty"
    return {
        "los": reason is None,
        "dqn": reason is None,
        "adult_telemetry": age_group in (*AGE_GROUPS, "18-30", "31-50", "51-70", "71+"),
        "reason": reason,
    }
