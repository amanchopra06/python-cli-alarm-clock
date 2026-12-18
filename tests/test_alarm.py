from datetime import time

import pytest

from alarm_clock.alarm import Alarm


def test_create_alarm_from_valid_time():
    alarm = Alarm.create("07:05", repeat_daily=True)
    assert alarm.alarm_time == time(7, 5)
    assert alarm.repeat_daily is True
    assert alarm.enabled is True
    assert alarm.id


@pytest.mark.parametrize("value", ["7:05", "24:00", "12:60", "abc", ""])
def test_reject_invalid_time(value):
    with pytest.raises(ValueError):
        Alarm.create(value)
