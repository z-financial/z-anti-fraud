# Documentation for an official release

**Proposed · Decision pending.** Keep the working documents in development. Before publishing, the project owner chooses the audience and approves the contents of each deliverable.

| Deliverable | Suggested contents |
| --- | --- |
| Application | Runtime files and required notices. Check the actual package or image. |
| User documentation | A release README, supported setup, versioned API contract, product behavior and relevant limitations. |
| Contributor or research edition | Add reviewed technical designs, decisions, code links or reproducible evidence where useful. Check permissions for figures, datasets and reports. |
| Reusable workflow | Share the generic `workflow/` directory independently if desired. It should work without this project's participant list. |

## Before publishing

- Build the release from an explicit list of approved files. Keep `AGENTS.md`, `NOA.md`, `CURRENT.md`, development planning, historical archives and private handoffs out of user-facing packages by default. Exclude `workflow/mailbox/.local/` from every export, including standalone workflow copies.
- Check examples, personal names, data rights, local settings, draft claims and references to unpublished files. Generate abstracts only from included topics or omit the collection.
- Open the exported README and follow its links in the release copy. Verify that the setup guide and contract match the shipped version. Record the revision, audience and approved file list.
- Review repository visibility separately. Omitting files from a package leaves the development repository and its Git history accessible to anyone with repository access.

This checklist changes no packaging rules or repository permissions.
