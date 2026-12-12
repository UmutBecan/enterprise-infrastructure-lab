# Backup capacity incident: a weekly job fails on a full disk

*Written from one incident in a small virtualization lab. Host names, addresses, container numbers and dates are left out on purpose. The numbers are the measured ones.*

## What happened

The weekly backup job covers four containers on one hypervisor host. It wrote its archives to the same disk the host runs from. That disk was at 81 percent. The archives had grown (the largest went from about 10 GB to 21.5 GB in a week), so the job ran the disk down to under 1 GB free while it was writing.

| Container | Result | Archive |
|---|---|---|
| A (development) | success | 21.5 GB |
| B (assistant) | success | 7.2 GB |
| C (agent control plane) | **failed** | none, last good archive 7 days old |
| D (automation) | success | 4.2 GB |

Container C also kept a half-removed backup snapshot (50 GB logical volume) and a lock, so the next backup and some admin actions were blocked.

No data loss was found. That is a weaker statement than it sounds: when a disk is full, the system journal may not be able to write either, so an empty error log is not proof of integrity. The database inside container C was never checked with an integrity tool at the time, and the record says so (`UNVERIFIED`).

## Timeline, in order of what mattered

1. The job finished with `job errors`. One of four containers had no new backup.
2. The failure was found by reading task logs, not by an alert. Detection was manual.
3. A guard script written during the incident made things worse before it helped (next section).
4. After approval: confirm no backup task is running, remove the stuck snapshot, release the lock, move backups to a dedicated volume, take a manual backup of container C and test the archive.

## The guard script that misfired

Two defects, both common:

- **Wrong process name.** The first version counted running backups with `pgrep -c vzdump`. The real process is named after the task id, so the count was always 0 and the script reported "backup finished" while it was still running (a false positive).
- **Pattern that matched itself.** The second version killed the job with `pkill -f "<pattern>"`. The pattern also matched the script's own SSH command line, so it ended its own session (exit 255). The real job kept running. A manual `kill` of the job was then refused by the access rules, correctly, because it would interrupt a workload. Nothing was bypassed.

Lessons:

- Match processes by exact name or PID file, never by a pattern that can match your own command line.
- A guard that kills a backup is a second incident waiting to happen. A guard should refuse to start work, not kill running work.

## Why a fixed threshold is not a capacity plan

The first guard used "act below 1.5 GB free". It fired at 887 MB, which is too late and ignores the facts that matter: how big the next archive will be, temporary space during compression, and the space the host needs to stay alive.

Use a preflight before the job starts:

```
free space  >=  last archive size x 1.3  +  reserve
```

[tools/backup_preflight.py](../tools/backup_preflight.py) implements this rule with the standard library only. With the numbers from this incident (18 GB free, last archive 18.8 GB) it fails and the job does not start:

```text
$ python tools/backup_preflight.py --path /var/backups --last-archive-gb 18.8
free 18.0 GiB, needed 26.4 GiB (last archive 18.8 x 1.30 + reserve 2.0)
RESULT: FAIL, short by 8.4 GiB; do not start the job, open an incident
$ echo $?
1
```

(The 18.0 GiB free value above is the figure from the incident, passed to the check in a test, not read from a real disk. Run it on your own path for your own numbers.) The factor 1.3 and the 2 GiB reserve are starting values: tune them to how fast your archives grow.

## Root cause and fixes

| Cause | Fix | State |
|---|---|---|
| Backups stored on the host's own disk | Dedicated thin-provisioned backup volume | done |
| No capacity check before the job | Preflight rule above, wired as a job precondition | rule written and tested; wiring is per environment |
| Detection by hand | Alert when a scheduled job returns errors | open |
| Scope gaps: several guests were not in the schedule at all | Classify every guest as in scope or deliberately out of scope | open |
| No restore evidence | Restore drill with a sealed record ([README](../README.md#run-a-restore-drill)) | pattern available; run it on real systems |
| Only one copy, in one failure domain | Off-host copy | open |

## Rules this incident turned into

- A backup counts when it has been restored and compared, not when the job says success.
- Deleting or unlocking anything on the host needs a named, specific approval. Cleanup candidates are listed first and nothing is deleted on a guess.
- Do not reboot a host while a recovery-critical guest has no fresh, verified backup.
- Write down what you could not verify. "No errors found" and "verified intact" are different sentences.

## What this does not show

One lab, one hypervisor, one incident. The factor and the reserve are not measured recommendations. The preflight checks space only; it does not check that the archive is readable (that is the restore drill's job).
