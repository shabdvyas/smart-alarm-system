#!/usr/bin/env python3
"""Smart Alarm System - alarms with repeat days, snooze logic, sleep-cycle
wake suggestions and a next-alarm finder. Stdlib only, demo is non-blocking."""
from datetime import datetime, time, timedelta

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


class Alarm:
    def __init__(self, label, hour, minute, repeat_days=None, snooze_minutes=9):
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError(f"Invalid time {hour}:{minute:02d}")
        self.label = label
        self.at = time(hour, minute)
        self.repeat_days = repeat_days  # set of 0=Mon..6=Sun, None = every day
        self.snooze_minutes = snooze_minutes
        self.enabled = True
        self.snoozed_until = None

    def next_ring(self, now=None):
        """Next datetime this alarm will ring, or None if disabled."""
        if not self.enabled:
            return None
        now = now or datetime.now()
        if self.snoozed_until and self.snoozed_until > now:
            return self.snoozed_until
        for offset in range(8):
            day = now.date() + timedelta(days=offset)
            if self.repeat_days is not None and day.weekday() not in self.repeat_days:
                continue
            ring = datetime.combine(day, self.at)
            if ring > now:
                return ring
        return None

    def snooze(self, now=None):
        now = now or datetime.now()
        self.snoozed_until = now + timedelta(minutes=self.snooze_minutes)
        return self.snoozed_until

    def describe(self):
        days = ("every day" if self.repeat_days is None
                else ", ".join(DAYS[d] for d in sorted(self.repeat_days)))
        state = "ON" if self.enabled else "OFF"
        return f"[{state}] {self.at:%I:%M %p}  {self.label}  ({days})"


def next_alarm(alarms, now=None):
    upcoming = [(a.next_ring(now), a) for a in alarms if a.next_ring(now)]
    if not upcoming:
        return None
    ring, alarm = min(upcoming, key=lambda x: x[0])
    return ring, alarm


def sleep_cycle_wake_times(bedtime, cycles=(4, 5, 6)):
    """Suggest wake times at the end of ~90-minute sleep cycles
    (+ ~14 minutes to fall asleep), so waking feels easier."""
    fall_asleep = bedtime + timedelta(minutes=14)
    return [(c, fall_asleep + timedelta(minutes=90 * c)) for c in cycles]


def format_countdown(target, now):
    delta = target - now
    hours, rem = divmod(int(delta.total_seconds()), 3600)
    minutes = rem // 60
    return f"in {hours}h {minutes}m" if hours else f"in {minutes}m"


if __name__ == "__main__":
    print("=" * 60); print("SMART ALARM SYSTEM - demo"); print("=" * 60)
    alarms = [
        Alarm("School wake-up", 6, 0, repeat_days={0, 1, 2, 3, 4}),
        Alarm("Weekend cricket", 7, 30, repeat_days={5, 6}),
        Alarm("Evening revision", 19, 0),
        Alarm("Old alarm", 5, 0),
    ]
    alarms[-1].enabled = False
    for alarm in alarms:
        print(" ", alarm.describe())

    now = datetime.now()
    print(f"\nNow: {now:%a %d %b, %I:%M %p}")
    found = next_alarm(alarms, now)
    if found:
        ring, alarm = found
        print(f"Next alarm: {alarm.label} at {ring:%a %I:%M %p} "
              f"({format_countdown(ring, now)})")

    snoozed = alarms[0].snooze(now)
    print(f"\nSnoozed '{alarms[0].label}' -> rings again {snoozed:%I:%M %p}")

    bedtime = now.replace(hour=22, minute=30, second=0, microsecond=0)
    print(f"\nGoing to bed at {bedtime:%I:%M %p}? Wake at a cycle end:")
    for cycles, wake in sleep_cycle_wake_times(bedtime):
        print(f"  {cycles} cycles ({cycles * 1.5:.1f} h sleep) -> wake {wake:%I:%M %p}")

    try:
        Alarm("Bad", 25, 0)
    except ValueError as exc:
        print(f"\nEdge case handled: {exc}")
