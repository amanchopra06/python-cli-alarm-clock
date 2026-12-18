# Python CLI Alarm Clock

A small, modular command-line alarm clock built with Python. It supports one-time and daily alarms, multiple alarms, snoozing, stopping, and deleting alarms.

## Requirements

- Python 3.10+
- `pytest` (tests only)

The application runtime uses only the Python standard library. No database, web server, or external scheduling service is required.

## Setup

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run

From the project root:

```bash
python -m alarm_clock.main
```

## Commands

| Command | Example | Description |
|---|---|---|
| Add one-time alarm | `add 07:30` | Rings once |
| Add daily alarm | `add 08:00 daily` | Rings once per day |
| List alarms | `list` | Lists configured alarms and status |
| Delete alarm | `delete a1b2c3d4` | Deletes an alarm by ID |
| Snooze | `snooze a1b2c3d4` | Snoozes for 5 minutes |
| Custom snooze | `snooze a1b2c3d4 10` | Snoozes for 10 minutes |
| Stop | `stop a1b2c3d4` | Stops a currently ringing alarm |
| Help | `help` | Shows command help |
| Exit | `exit` | Stops the scheduler and exits |

Times must use strict 24-hour `HH:MM` format, including leading zeroes.

## Design

- `alarm.py`: domain model and time input validation.
- `manager.py`: alarm lifecycle, due-time calculation, recurrence, snooze, and thread-safe state.
- `scheduler.py`: background thread that checks for due alarms without blocking terminal input.
- `cli.py`: command parsing, user feedback, and application lifecycle.
- `main.py`: executable entry point.

The scheduler calls the manager for due alarms. The manager owns alarm state and protects it with a lock because the CLI thread and scheduler thread access the same objects.

## Behaviour and trade-offs

- Alarms are held in memory and are lost when the process exits. This is intentional because persistence/database functionality is outside the assignment scope.
- The scheduler checks twice per second. A due alarm is triggered during its scheduled minute; exact millisecond timing is not a goal for this CLI exercise.
- The terminal bell (`\a`) is best-effort and depends on terminal settings. A visible terminal notification is also printed.
- A one-time alarm is disabled after it fires. A daily alarm remains enabled and fires at most once per calendar day.
- Snoozing schedules a one-off re-trigger and does not change the alarm's original configured time.
- The application uses a daemon scheduler thread and signals it to stop during shutdown.

## Tests

```bash
pytest -v
```

The tests cover time validation, alarm creation, listing, deletion, one-time triggering, daily recurrence, snoozing, and stopping.

## Manual smoke test

1. Run the application.
2. Add an alarm for one or two minutes ahead, for example `add 07:32`.
3. Run `list` and note the alarm ID.
4. Wait for the notification.
5. Try `snooze <id> 1`, then `stop <id>`.
6. Add a daily alarm and verify it appears as daily in `list`.
7. Exit with `exit`.

## Possible future improvements

- Persist alarms to a local JSON file (only if requirements change).
- Add configurable notification sounds per operating system.
- Add timezone-aware scheduling.
- Add structured command history and richer terminal formatting.
