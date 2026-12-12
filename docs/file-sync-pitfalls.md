# File sync between a workstation and a server: pitfalls from running it

*Notes from running a continuous file sync (Syncthing) between a Windows workstation and a Linux container for a documents-and-notes workspace. Device identifiers, host names and addresses are left out.*

## Setup in one paragraph

One folder, two devices, both directions, with versioning on the server side so a deleted file can come back. The sync interface listens on localhost only and the sync port is not forwarded to the internet. A one-way copy of session data (workstation sends, server only receives, deleted files kept in a trash) serves as a backup.

## What went wrong, and what I do now

1. **A reinstall changes the device identity.** After a workstation reinstall the new device had a different ID. The server waited for the old ID, so nothing synced for six days and I did not notice. Recovery: back up both sides, enable versioning, pair the new device to the existing folder, then resolve the 49 conflict copies one by one by comparing both versions. Now: record the device ID, and alert on "folder not synced for N hours", not on the process running.
2. **Low free space on the workstation stops every folder.** When free space on the system drive falls under 1 percent the program refuses to write its own database and pauses all folders at once. Treat the workstation's free space as a sync dependency.
3. **The settings file on disk can be stale.** The running device's identity differed from the one in the file on disk. Read settings from the running instance's interface, not from the file.
4. **Ignore rules are per device and do not sync themselves.** `node_modules`, build output, environment files, logs and the editor's workspace state are ignored. When a rule changes it must be changed on every device by hand.
5. **A missing mount can stop a guest from starting.** The server's backup directory is a mounted disk marked `nofail`; if the disk is absent the container that bind-mounts it will not start. Know the one command that removes the mount from the container.
6. **Shortcuts that overwrite are not shortcuts.** I do not use "override changes" or "revert local changes" to clear a warning. Conflicts are resolved by keeping both versions and merging.

## What this does not claim

One workstation, one server, one folder pair, one incident. It is a working note, not a comparison of sync tools.
