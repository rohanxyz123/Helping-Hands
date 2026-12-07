from datetime import datetime


def parse_timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def transform_applications(pages):
    latest_applications = {}

    # Keep the newest version if an application appears more than once.
    for page in pages:
        for application in page["data"]:
            application_id = application["id"]
            previous = latest_applications.get(application_id)

            if previous is None or (
                parse_timestamp(application["updated_at"])
                > parse_timestamp(previous["updated_at"])
            ):
                latest_applications[application_id] = application

    applications = []
    candidates = {}
    application_stages = []
    time_to_hire = []

    # Process older records first so newer candidate details take priority.
    ordered_applications = sorted(
        latest_applications.values(),
        key=lambda application: parse_timestamp(application["updated_at"]),
    )

    for application in ordered_applications:
        application_id = application["id"]
        candidate = application["candidate"]
        candidate_id = candidate["id"]

        candidates[candidate_id] = {
            "candidate_id": candidate_id,
            "name": candidate["name"],
            "email": candidate["email"],
            "postcode": candidate["postcode"],
        }

        applications.append({
            "application_id": application_id,
            "candidate_id": candidate_id,
            "job_id": application["job_id"],
            "status": application["status"],
            "created_at": application["created_at"],
            "updated_at": application["updated_at"],
        })

        applied_at = None
        hired_at = None
        ordered_stages = sorted(
            application["stage_history"],
            key=lambda event: parse_timestamp(event["entered_at"]),
        )

        for event in ordered_stages:
            stage = event["stage"]
            entered_at = parse_timestamp(event["entered_at"])

            application_stages.append({
                "application_id": application_id,
                "stage": stage,
                "entered_at": event["entered_at"],
            })

            if stage == "applied" and applied_at is None:
                applied_at = entered_at
            elif stage == "hired" and applied_at is not None and hired_at is None:
                hired_at = entered_at

        if application["status"] == "hired" and hired_at is not None:
            elapsed_days = (hired_at - applied_at).total_seconds() / 86400
            time_to_hire.append({
                "application_id": application_id,
                "elapsed_days": elapsed_days,
            })

    return {
        "applications": applications,
        "candidates": list(candidates.values()),
        "application_stages": application_stages,
        "time_to_hire": time_to_hire,
    }