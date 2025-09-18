from __future__ import annotations
from datetime import datetime
from typing import Optional
from zoneinfo import ZoneInfo
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger



scheduler = BackgroundScheduler()

def update_reservation_statuses_pl():
    """Automatyczna aktualizacja statusów rezerwacji."""
    print(f"[{datetime.now()}] Start aktualizacji rezerwacji...")
    db: Session = SessionLocal()
    try:
        now = datetime.now()
        # rezerwacje aktywne, które już się skończyły
        q = (
            db.query(models.Reservation)
            .filter(models.Reservation.reservation_status_id == models.ResStatus.SCHEDULED)
            .filter(models.Reservation.end_time < now)
        )
        updated = 0
        for res in q.all():
            res.reservation_status_id = models.ResStatus.COMPLETED
            updated += 1
        db.commit()
        print(f"[{datetime.now()}] Zaktualizowano {updated} rezerwacji.")
        return updated
    except Exception as e:
        print(f"[{datetime.now()}] Błąd w schedulerze: {e}")
        db.rollback()
    finally:
        db.close()

def start_scheduler():
    """Startuje scheduler jeśli jeszcze nie działa."""
    if not scheduler.running:
        scheduler.add_job(
            update_reservation_statuses_pl,
            trigger=IntervalTrigger(minutes=5),
            id="reservations-autofinish",
            replace_existing=True,
            coalesce=True,
            max_instances=1,
        )
        scheduler.start()
        print("Scheduler wystartował (aktualizacja co 5 minut).")

def stop_scheduler():
    """Zatrzymuje scheduler."""
    if scheduler.running:
        scheduler.shutdown()
        print("Scheduler został zatrzymany.")

