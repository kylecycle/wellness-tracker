"""
Wellness Tracker CLI — calls service layer directly (no HTTP).

Usage:
  wellness users list
  wellness users create --name "Alice"
  wellness medications list --user 1
  wellness medications add --user 1 --name "Vitamin D"
  wellness entries log --user 1 --date 2026-03-26 --mood HAPPY --activity ACTIVE
  wellness medications mark --user 1 --date 2026-03-26 --med 2 --taken
"""

import sys
from datetime import date
from pathlib import Path

import typer

# Ensure backend package is importable when run as a script
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import SessionLocal  # noqa: E402
from models.daily_entry import Mood, ActivityLevel  # noqa: E402
from schemas import (  # noqa: E402
    UserCreate,
    UserUpdate,
    MedicationCreate,
    DailyEntryCreate,
    DailyEntryUpdate,
    MedicationLogUpdate,
)
from services import (  # noqa: E402
    UserService,
    MedicationService,
    DailyEntryService,
)

app = typer.Typer(help="Wellness Tracker CLI")
users_app = typer.Typer(help="Manage users")
meds_app = typer.Typer(help="Manage medications")
entries_app = typer.Typer(help="Manage daily entries")

app.add_typer(users_app, name="users")
app.add_typer(meds_app, name="medications")
app.add_typer(entries_app, name="entries")


# --- Users ---

@users_app.command("list")
def users_list() -> None:
    with SessionLocal() as db:
        users = UserService(db).list_users()
    if not users:
        typer.echo("No users found.")
        return
    for u in users:
        typer.echo(f"[{u.id}] {u.name} (family_id={u.family_id})")


@users_app.command("create")
def users_create(name: str = typer.Option(..., help="User name")) -> None:
    with SessionLocal() as db:
        user = UserService(db).create_user(UserCreate(name=name))
    typer.echo(f"Created user [{user.id}] {user.name}")


@users_app.command("update")
def users_update(
    user_id: int = typer.Option(..., "--user"),
    name: str = typer.Option(..., help="New name"),
) -> None:
    with SessionLocal() as db:
        user = UserService(db).update_user(user_id, UserUpdate(name=name))
    typer.echo(f"Updated user [{user.id}] {user.name}")


# --- Medications ---

@meds_app.command("list")
def meds_list(user_id: int = typer.Option(..., "--user")) -> None:
    with SessionLocal() as db:
        meds = MedicationService(db).list_medications(user_id)
    if not meds:
        typer.echo("No medications found.")
        return
    for m in meds:
        status = "active" if m.is_active else "inactive"
        typer.echo(f"[{m.id}] {m.name} ({status})")


@meds_app.command("add")
def meds_add(
    user_id: int = typer.Option(..., "--user"),
    name: str = typer.Option(..., help="Medication name"),
) -> None:
    with SessionLocal() as db:
        med = MedicationService(db).create_medication(user_id, MedicationCreate(name=name))
    typer.echo(f"Added medication [{med.id}] {med.name} for user {user_id}")


@meds_app.command("mark")
def meds_mark(
    user_id: int = typer.Option(..., "--user"),
    entry_date: date = typer.Option(..., "--date", formats=["%Y-%m-%d"]),
    med_id: int = typer.Option(..., "--med"),
    taken: bool = typer.Option(..., "--taken/--not-taken"),
) -> None:
    with SessionLocal() as db:
        log = DailyEntryService(db).set_medication_taken(
            user_id, entry_date, med_id, MedicationLogUpdate(taken=taken)
        )
    status = "taken" if log.taken else "not taken"
    typer.echo(f"Medication {med_id} marked as {status} for {entry_date}")


# --- Entries ---

@entries_app.command("log")
def entries_log(
    user_id: int = typer.Option(..., "--user"),
    entry_date: date = typer.Option(default_factory=date.today, "--date", formats=["%Y-%m-%d"]),
    mood: str | None = typer.Option(None, help="VERY_SICK|SICK|NEUTRAL|HAPPY|VERY_HAPPY"),
    activity: str | None = typer.Option(None, help="VERY_LAZY|LAZY|NORMAL|ACTIVE|VERY_ACTIVE"),
    journal: str | None = typer.Option(None, help="Journal text"),
) -> None:
    parsed_mood: Mood | None = None
    parsed_activity: ActivityLevel | None = None
    try:
        if mood:
            parsed_mood = Mood(mood.upper())
        if activity:
            parsed_activity = ActivityLevel(activity.upper())
    except ValueError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)

    with SessionLocal() as db:
        svc = DailyEntryService(db)
        existing = svc.get_entry(user_id, entry_date)
        if existing is None:
            entry = svc.create_entry(
                user_id,
                DailyEntryCreate(
                    date=entry_date,
                    mood=parsed_mood,
                    activity_level=parsed_activity,
                    journal=journal,
                ),
            )
        else:
            entry = svc.update_entry(
                user_id,
                entry_date,
                DailyEntryUpdate(
                    mood=parsed_mood,
                    activity_level=parsed_activity,
                    journal=journal,
                ),
            )
    typer.echo(f"Entry saved for {entry_date}: mood={entry.mood}, activity={entry.activity_level}")


@entries_app.command("show")
def entries_show(
    user_id: int = typer.Option(..., "--user"),
    entry_date: date = typer.Option(default_factory=date.today, "--date", formats=["%Y-%m-%d"]),
) -> None:
    with SessionLocal() as db:
        entry = DailyEntryService(db).get_entry(user_id, entry_date)
    if entry is None:
        typer.echo(f"No entry for {entry_date}.")
        return
    typer.echo(f"Date: {entry.date}")
    typer.echo(f"Mood: {entry.mood}")
    typer.echo(f"Activity: {entry.activity_level}")
    typer.echo(f"Journal: {entry.journal}")
    typer.echo(f"Medications taken: {sum(1 for ml in entry.medication_logs if ml.taken)}/{len(entry.medication_logs)}")


if __name__ == "__main__":
    app()
