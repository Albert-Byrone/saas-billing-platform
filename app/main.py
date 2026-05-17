from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Header, HTTPException

app = FastAPI()

USERS = {
    "free-token": {
        "user_id": "user_free",
        "tier": "free",
        "grace_until": None,
    },
    "premium-token": {
        "user_id": "user_premium",
        "tier": "premium",
        "grace_until": None,
    },
    "grace-token": {
        "user_id": "user_grace",
        "tier": "free",
        "grace_until": datetime.now(timezone.utc) + timedelta(days=3),
    },
    "expired-grace-token": {
        "user_id": "user_expired",
        "tier": "free",
        "grace_until": datetime.now(timezone.utc) - timedelta(days=3),
    },
}


def current_user(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing token")

    token = authorization.removeprefix("Bearer ").strip()
    user = USERS.get(token)

    if not user:
        raise HTTPException(status_code=401, detail="invalid token")

    return user


def has_premium_access(user: dict) -> bool:
    if user["tier"] == "premium":
        return True

    grace_until = user.get("grace_until")
    if grace_until and grace_until > datetime.now(timezone.utc):
        return True

    return False


def premium_payload(user: dict, source: str):
    return {
        "feature": "premium_analytics",
        "source": source,
        "user_id": user["user_id"],
        "premium_metrics": {
            "forecast": 98,
            "retention_score": 87,
        },
    }


@app.get("/api/dashboard")
def dashboard(authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    return {
        "user_id": user["user_id"],
        "tier": user["tier"],
        "widgets": ["usage", "billing_summary"],
    }


@app.get("/api/reports/basic")
def basic_reports(authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    return {
        "user_id": user["user_id"],
        "report": "basic_usage",
        "rows": [1, 2, 3],
    }


@app.get("/api/features/premium-analytics")
def documented_premium_analytics(authorization: str | None = Header(default=None)):
    user = current_user(authorization)

    if not has_premium_access(user):
        raise HTTPException(status_code=403, detail="premium subscription required")

    return premium_payload(user, "documented")


@app.get("/internal/analytics/premium")
def hidden_premium_analytics(authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    return premium_payload(user, "hidden")


@app.get("/api/v1/legacy/premium-report")
def legacy_premium_report(authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    return premium_payload(user, "legacy")


@app.get("/api/billing/status")
def billing_status(authorization: str | None = Header(default=None)):
    user = current_user(authorization)
    return {
        "user_id": user["user_id"],
        "tier": user["tier"],
        "premium_access": has_premium_access(user),
    }
