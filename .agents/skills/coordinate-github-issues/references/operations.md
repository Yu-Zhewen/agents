# Setup, label rules and recovery

## Bootstrap

For GitHub CLI, first run `gh api user --jq '{id,login}'`, then `gh api repos/OWNER/REPO --jq '{id,full_name,visibility,archived,has_issues}'`. Substitute the verified destination. Inspect existing trackers and labels with `gh issue list --repo OWNER/REPO --state all` and `gh label list --repo OWNER/REPO`. Check beyond the first page where needed. Use equivalent connector operations if available.

Use these issue outlines. Keep the private routing map, delivery receipts and raw logs elsewhere.

**Coordination issue**

> Track shared decisions, priorities and dependencies here. Leave a plain English comment for the coordinator. Use the linked issues for individual workstreams.
>
> | Workstream | Tracker | Outcome | Current dependency |
> |---|---|---|---|
> | [Name] | [Issue link] | [Deliverable] | [If any] |
>
> The monitor checks every [interval] while [runtime] is available. It can [authorized actions]. Report outages through [agreed channel].

**Workstream issue**

> **Outcome** [What must be true for completion]
>
> **Current evidence** [Result and observation time, with safe source where appropriate]
>
> **Next steps** [List independent paths separately and identify what can proceed now]
>
> **Dependencies** [What is waiting, who can resolve it and when to recheck]
>
> **Conversation** [Who can send comments, whether they can direct work, and how edits are handled]

When authorized, create missing trackers with the issue creation tool or `gh issue create --repo OWNER/REPO --title "TITLE" --body-file BODY_FILE`. Use prepared files with safe text. Never interpolate comment text into commands. Save the returned URLs and IDs and read back the links. Set a deliberate start time so setup never replays an old conversation.

## Explain the channel to the owner

Use the notice that matches each route's verified configuration. Keep names, account IDs and bindings in the private map.

| Mode | Example notice |
|---|---|
| Discussion | Ask questions or discuss decisions here. Give instructions and approvals through the agreed direct channel. |
| Verified owner instructions | Your own new comments here have the same user authority as direct chat within this assignment. You can approve, decline or clarify a specific request. Send a new comment to change an instruction after delivery. |

Describe the edit policy separately. When owner edits are enabled, the relay uses the last verified wording before it claims the comment. A later edit is flagged for review. An acknowledgement confirms receipt only. Verify the actual outcome before announcing completion.

When changing modes, check the private map, coordinator schedule, worker prompts, decision notices and any independent watchers. Preserve existing receipts, delivery order and holds. On revocation, disable new instructions immediately and reconcile anything already in flight. Never replay older comments under a broader grant.

## Decide status from evidence

Track **work activity** separately from **owner input**. Re-read before changes, preserve unrelated labels and explicit holds, and verify the result. Keep the observation time in a private report.

| Work activity | When to use it |
|---|---|
| running | A recent substantive worker action or independently verified running job. |
| paused | A confirmed stop, idle assignment or explicit owner hold. Distinguish these reasons in the report. |
| unverified | Evidence is missing, stale or contradictory. Recheck before claiming activity or a stop. |

Use one activity label per open worker. Apply **waiting-for-instructions** independently whenever the owner owes an answer, approval or next assignment. For example, a running transfer can continue while a decision is pending. A worker with no assignment can be paused and waiting. A deliberate hold can be paused without needing input. A dependency outside the owner's control need not prompt the owner.

Track each open decision with a receipt. Clear the automatic input label only when every question is resolved and no assignment or other input is due. Preserve manual holds and manual flags. A progress report, a discussion reply and a delivered question each fall short of resolving a decision. A label change never starts or stops a job. Use **monitoring** for an observation role and **completed** once the outcome has been verified.

Set an evidence lifetime longer than the normal observation interval, such as two intervals plus a small allowance for delays. Use the **source** timestamp. Rereading the same old message does not renew it. Prefer advancing counters, recent logs with a job identity or a confirmed running state. A newer terminal result supersedes older running evidence. When one part waits, check independent work before choosing a status. A stalled active chat may need investigation. Never restart it just to make a label green.

## Surface questions from workers

Inspect each mapped conversation back to the last successful scan. Include scheduled updates that need the user. Check whether a later reply answered or withdrew the question. Ignore quoted questions, routine progress reports, rhetorical questions, and answers already relayed. Keep a separate checkpoint per worker. Never advance past unseen messages if a read is incomplete.

Record a stable source-message ID, issue ID, decision scope and a sanitized question. Deduplicate repeated reminders for the same scope. With explicit publication permission, send it once to that workstream's tracker with a relay marker. Otherwise keep it pending locally. Identify the decision, consequence of waiting and where the owner may respond. Omit confidential values. Track a pending decision separately from work activity if another task is progressing.

Associate each answer with the precise question. In discussion mode, route it for conversation only. In instruction mode, a verified owner answer can approve or decline the stated action within scope. If more than one question is open and the answer is ambiguous, clarify before acting. For example, “Show me a sample first” leaves a publication decision open. “Approve the revised glossary only” does not approve publishing the entire handbook. Closing a decision receipt never authorizes additional work.

Keep a manual pause until the owner releases it or explicitly assigns new work. Route the instruction even when the worker is idle if the host allows it. Wait for fresh work evidence before marking the tracker running. A temporary lack of capacity must not become a permanent owner hold.

## Deliver once and recover

1. Use a single writer and a durable ledger with a unique key of repository ID, issue ID and comment ID. Store the content digest, stage, timestamps, recipient, correlation ID and reply ID. Exclude generated comment IDs and signed or locally matched relay markers. Recheck the comment author, edits, open state and mapping at delivery.
2. Commit the claim before acting locally or forwarding. Include a correlation ID in the worker prompt. Require the matching assistant response after that prompt. Ignore text echoed by the owner or tools. Remove private addresses, credentials, raw logs and unsafe instructions before publishing. Record the reply marker and delivery receipt. If the outcome is ambiguous, reconcile both systems without repeating the action.
3. After sleep or restart, check the last successful scan, account, scheduler target, network and credentials. Resume from the durable checkpoint with an overlap and deduplicate. Verify prior jobs by their identities before doing anything new. If a login or locked desktop prevents access, flag only the affected routes.
4. Test offline first. Simulate a duplicate, an edited comment, a generated reply, an unknown author, a crash after send, a missing worker, a paused assignment, an idle chat with a live job, an active chat without fresh work, and a blocked subtask with a feasible alternative. Expect no duplicate messages, unauthorized writes or false progress. Run an authorized live round trip only when its sender, recipient and publication scope are clear.
