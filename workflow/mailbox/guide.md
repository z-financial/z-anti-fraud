# Using the local mailbox

[Mailbox home](README.md) · [Handoff template](../templates/handoff.md)

## First use

Both participants need access to the **same working directory**. Agree on a stable name for each participant. Run these commands from the repository root with Python 3.10 or later. No packages or background service are required.

1. Check that Git ignores `workflow/mailbox/.local/INDEX.md` with `git check-ignore -v workflow/mailbox/.local/INDEX.md`. Keep the [ignore rules](.gitignore) when copying the tool.
2. On first setup only, run `python workflow/mailbox/mailbox.py init`. This creates the local register and preserves existing entries. If a previously used register is missing, verify the checkout and backups before initializing anything.
3. Confirm both participants can see the same register. For the first real handoff, check that the recipient can find the original text and identify the same revision or local changes. If either participant lacks access, use the [fallback](#when-access-is-limited).

## Check mail

Check at the start of substantial work, when taking a handoff or review, before reporting completion and when asked. Posting cannot wake another session. For an urgent request, ask the owner to prompt the recipient. Casual conversation needs no polling.

```sh
python workflow/mailbox/mailbox.py list Engineer
python workflow/mailbox/mailbox.py list
python workflow/mailbox/mailbox.py list --all
```

Replace `Engineer` with your recipient name. The first command shows your open letters. The second shows all open letters, including requests you sent that need more material. The third includes completed letters so you can check previous work and linked replies. You can also read `workflow/mailbox/.local/INDEX.md` directly. Reading leaves the register unchanged.

## Send and answer

1. **Write the letter in the original conversation.** Follow the [handoff template](../templates/handoff.md). Identify the sender, recipient, request, visible revision and any uncommitted changes. Before posting, check for an existing request or reply. Keep drafts unregistered.
2. **Register the request.** Give the tool a short request and a locator containing the application, date, exact visible conversation title and a distinctive, non-sensitive phrase. Put the returned `MB-` ID on the first line of the letter. If the letter is already posted, add the ID in a follow-up there. Each field takes 1–160 printable characters on one line without a vertical bar. Repeating an open post with the same participants, request, locator and parent returns the existing entry. Participant names are case-insensitive.
3. **Read before acknowledging.** Check the ID, sender, original text, surrounding context, materials, revision and any later replies. If something is missing, use `missing` and say what you need. If the intent is unclear, ask the owner about the specific ambiguity. Continue independent work. Use `ack` once the material is available and understood.
4. **Report the outcome.** Write the result, evidence, limits and any next action in the conversation. When the sender needs to act, register a separate reply with `--reply` and reverse the participants. Close the acknowledged request with `done`, citing the result or reply ID. A simple acknowledgment needs no reply. Each reply has its own status. A completed entry stays closed.

This synthetic example assumes an empty disposable register. Use the actual IDs returned by the tool. Skip the missing step when all material is available.

```sh
python workflow/mailbox/mailbox.py post Reviewer Engineer "Check the expiry boundary" "Review chat · 2027-01-02 · Reservations · expiry at noon"
python workflow/mailbox/mailbox.py missing Engineer MB-0001 "The boundary table is absent"
# The sender supplies the missing table in the original conversation.
python workflow/mailbox/mailbox.py ack Engineer MB-0001
python workflow/mailbox/mailbox.py post Engineer Reviewer "Review the corrected table" "Engineering chat · 2027-01-02 · Expiry check · noon case corrected" --reply MB-0001
python workflow/mailbox/mailbox.py done Engineer MB-0001 "Boundary verified. See MB-0002"
python workflow/mailbox/mailbox.py ack Reviewer MB-0002
python workflow/mailbox/mailbox.py done Reviewer MB-0002 "Table matches the agreed boundary"
```

## When access is limited

If a conversation is inaccessible or truncated, leave the item marked missing. The sender can supply the minimum permitted excerpt through an approved private channel or in the shared `.local/` directory and give its relative path. Identify excerpts and gaps. Never assume that registering a location grants access.

If the checkout itself is unavailable, use the handoff template through an approved channel or ask the owner to relay it. Include any existing ID and the relevant revision. Check for earlier replies before resuming locally. Another clone or worktree has a separate register.

## Privacy and maintenance

Only the tool, tests, ignore rules and guides belong in Git. The tool also creates a private `.local/.gitignore` so mail stays ignored when switching to older branches. Exclude the whole `.local/` directory from copies, build contexts and releases. An ignored directory is still readable by anyone with filesystem access. Keep secrets and customer data out.

Use the tool for updates. It serializes writers and replaces the register in one operation. If validation fails, check the original and restore a verified backup before continuing.

IDs are local to one register. Names help route letters and do not authenticate participants. Receipt and completion carry no authority to approve a design, implement a change, publish or perform Git operations. Preserve agreed decisions, reasoning and verification limits in the owning documents so readers can understand them independently.

Run `python workflow/mailbox/test_mailbox.py -v` to exercise temporary copies without touching the working register.
