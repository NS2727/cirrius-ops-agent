# Time Tracking Reference

Detailed time tracking operations.

## Table of Contents

- [Timer Operations](#timer-operations)
- [Manual Time Entries](#manual-time-entries)
- [Querying Time](#querying-time)

## Timer Operations

### Start Timer

```
start_time_tracking
  task_id: "abc123"
```

Starts timer for current user on specified task.

### Stop Timer

```
stop_time_tracking
```

Stops the currently running timer. No parameters needed.

### Check Current Timer

```
get_current_time_entry
```

Returns active timer status:
- Task being tracked
- Duration so far
- Start time

## Manual Time Entries

### Log Time with Duration

```
add_time_entry
  task_id: "abc123"
  duration: 3600000  # milliseconds
  billable: true
```

**Duration conversions:**
- 15 min = 900000
- 30 min = 1800000
- 1 hour = 3600000
- 2 hours = 7200000
- 4 hours = 14400000
- 8 hours = 28800000

### Log Time with Start/End

```
add_time_entry
  task_id: "abc123"
  start: "2026-02-04T09:00:00Z"
  end: "2026-02-04T11:30:00Z"
  billable: true
```

**Note:** Use ISO 8601 format with timezone.

### Log Time with Description

```
add_time_entry
  task_id: "abc123"
  duration: 5400000  # 1.5 hours
  billable: true
  description: "Code review and feedback"
```

## Querying Time

### Get Time Entries for Task

```
get_task_time_entries
  task_id: "abc123"
```

Returns all logged time for a task:
- User who logged
- Duration
- Start/end times
- Billable status
- Description

## Common Patterns

### Track Work Session

```
1. start_time_tracking(task_id)
   ... work happens ...
2. stop_time_tracking()
3. get_task_time_entries(task_id)  # verify logged
```

### Log Yesterday's Time

```
add_time_entry
  task_id: "abc123"
  start: "2026-02-03T14:00:00Z"
  end: "2026-02-03T16:30:00Z"
  billable: true
  description: "Client meeting and follow-up"
```

### Quick Time Log

When [USER_NAME] says "log 2 hours on [task]":

```
1. search_workspace(query="[task name]")
2. add_time_entry(task_id, duration=7200000, billable=true)
3. Confirm: "Logged 2 hours on '[task name]'"
```
