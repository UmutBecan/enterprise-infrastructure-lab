# Disk auto-grow with guardrails

*A policy I run on one small hypervisor host, written as a pattern. The script itself is not published; this page describes the rules and why each one exists. The numbers are my settings, not recommendations.*

## Why

Containers on thin-provisioned storage fill up without warning. After a backup job failed on a full disk (see [backup-capacity-incident.md](backup-capacity-incident.md)) I wanted the boring case handled by a timer, and a human involved only when something looks wrong.

## The policy

When a container's root filesystem passes **90 percent** full, grow it by **20 GB**. Hourly timer, one decision per run.

## The guardrails, and what each one prevents

| Guardrail | What it prevents |
|---|---|
| One growth per run | A bug or a runaway process turning into a chain of growths within one hour |
| Pool check before: thin pool under 85 percent used | Growing a guest into a pool that is itself nearly full |
| Pool check after: at least 50 GB of physical space would remain | Promising space the pool cannot actually back (thin provisioning can be oversubscribed) |
| 24-hour wait between growths of the same guest | Hiding a leak: a guest that needs a second growth the same day needs a human |
| Hard ceiling (200 GB per guest) | Unbounded growth |
| Unreadable value means no growth | Acting on a parse error or an empty reading |
| A failed resize writes a stop file for that guest | Retrying a failing change every hour |
| Host filesystems: warn only | Resizing the thing everything else runs on |
| Physical disks on the workstation side: warn only | There is nothing to grow automatically |

## What a person still decides

- Why the disk filled. Growth buys time; it does not explain a leak. A growth and a warning are both sent as a notification, and a stale or missing status file raises its own alert after three hours.
- Anything over the ceiling, anything blocked by a stop file, and anything on the host itself.

## Tested like this

A dry-run mode ran the full decision path with the reserve set impossibly high; that must produce exactly one notification and no resize. I ran it once that way before trusting the timer. This is a design verified by one dry run on one host, not a tested library.

## Limits of this approach

- It changes capacity, not cause. Pair it with a growth-rate view, or you will pay for a leak for months.
- Thin provisioning means the sum of the guests can exceed the pool. The "space remaining after growth" rule is the only thing standing between a growth and a pool that fills for everyone.
- A guest that starts on a missing mount can fail to boot; mark such mounts `nofail` and know the recovery step.
