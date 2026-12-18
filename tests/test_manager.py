from datetime import datetime, time, timedelta

import pytest

from alarm_clock.alarm import Alarm
from alarm_clock.manager import AlarmManager


def test_add_list_and_delete_alarm():
    manager = AlarmManager()
    alarm = manager.add(Alarm.create("08:30"))
    assert manager.list_alarms() == [alarm]
    assert manager.delete(alarm.id) is True
    assert manager.list_alarms() == []
    assert manager.delete(alarm.id) is False


def test_one_time_alarm_triggers_once():
    manager = AlarmManager()
    alarm = manager.add(Alarm.create("08:30"))
    now = datetime(2026, 12, 18, 8, 30, 10)

    assert manager.due_alarms(now) == [alarm]
    assert alarm.enabled is False
    assert manager.due_alarms(now) == []


def test_daily_alarm_triggers_only_once_per_day():
    manager = AlarmManager()
    alarm = manager.add(Alarm.create("08:30", repeat_daily=True))
    now = datetime(2026, 12, 18, 8, 30, 10)

    assert manager.due_alarms(now) == [alarm]
    assert manager.due_alarms(now + timedelta(seconds=20)) == []
    # A ringing alarm remains active until the user stops or snoozes it.
    assert manager.stop(alarm.id) is True
    assert manager.due_alarms(now + timedelta(days=1)) == [alarm]


def test_snooze_and_stop():
    manager = AlarmManager()
    alarm = manager.add(Alarm.create("08:30"))
    now = datetime(2026, 12, 18, 8, 30)
    manager.due_alarms(now)

    snooze_until = manager.snooze(alarm.id, 5, now)
    assert snooze_until == now + timedelta(minutes=5)
    assert manager.due_alarms(now + timedelta(minutes=4)) == []
    assert manager.due_alarms(now + timedelta(minutes=5)) == [alarm]
    assert manager.stop(alarm.id) is True
    assert manager.stop(alarm.id) is False


def test_snooze_requires_ringing_alarm():
    manager = AlarmManager()
    alarm = manager.add(Alarm.create("08:30"))
    with pytest.raises(ValueError):
        manager.snooze(alarm.id, 5, datetime(2026, 12, 18, 8, 30))


def test_snooze_duration_is_bounded():
    manager = AlarmManager()
    alarm = manager.add(Alarm.create("08:30"))
    manager.due_alarms(datetime(2026, 12, 18, 8, 30))
    with pytest.raises(ValueError):
        manager.snooze(alarm.id, 0)
