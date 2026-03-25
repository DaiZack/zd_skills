---
name: gitlab-mr
description: >
  Interact with the self-hosted GitLab instance (it-forge.coface.dns) to manage Merge Requests.
  Use this skill whenever the user wants to: read MR comments/discussions, reply to MR review comments,
  push code to a branch, resolve discussions, or any other GitLab MR workflow.
  Also use it when the user mentions: MR, merge request, GitLab, review comments, push to branch,
  reply to reviewer, or discussion threads.
---

# GitLab Merge Request Skill

Interact with the self-hosted GitLab instance at `it-forge.coface.dns` using the **glab CLI tool**.

## Prerequisites

- **glab** must be installed and authenticated. Verify with:
  ```bash
  glab auth status
  ```
  
- To log in:
  ```bash
  glab auth login --hostname it-forge.coface.dns
  ```

- Git remote `origin` must point to the GitLab project.
- The token needs `api` scope for reading/writing MR comments and `write_repository` for pushing.

## Commands Reference

All commands should be run from the project root directory.

### View MR details

```bash
glab mr view <MR_IID>
```

For JSON output:
```bash
glab api projects/:id/merge_requests/<MR_IID>
```

### List all notes/comments on an MR

```bash
glab mr note list <MR_IID>
```

For detailed JSON output:
```bash
glab api projects/:id/merge_requests/<MR_IID>/notes
```

### View threaded discussions

```bash
glab api projects/:id/merge_requests/<MR_IID>/discussions
```

Returns discussion threads with each discussion containing a list of `notes`. The first note is the
original comment; subsequent notes are replies. Key fields per note:

- `author.username` — who wrote it
- `system` — `true` for auto-generated notes (commits, status changes)
- `resolved` — whether the thread is resolved
- `position.new_path` — file the comment is on (for diff notes)
- `position.new_line` — line number
- `body` — the comment text

To find **unreplied reviewer comments**: filter discussions where:
1. The first note is NOT by you (not the MR author)
2. The first note is NOT a system note
3. No subsequent note in the thread is by you

### Reply to a discussion

```bash
glab api -X POST projects/:id/merge_requests/<MR_IID>/discussions/<DISCUSSION_ID>/notes -f body="<reply_text>"
```

`DISCUSSION_ID` is the discussion's `id` field (a hex string like `9906617d51a...`).

### Add a top-level MR comment

```bash
glab mr note <MR_IID> -m "<comment_text>"
```

Or via API:
```bash
glab api -X POST projects/:id/merge_requests/<MR_IID>/notes -f body="<comment_text>"
```

### Resolve a discussion

```bash
glab api -X PUT projects/:id/merge_requests/<MR_IID>/discussions/<DISCUSSION_ID> -f resolved=true
```

### Get current user info

```bash
glab api user
```

### Check authentication status

```bash
glab auth status
```

## Git Push

Push the current branch to origin:

```bash
git push origin <BRANCH_NAME>
```

Or use glab to push and open MR:

```bash
glab mr create --push
```

## Typical MR Review Workflow

1. **View MR and discussions**:
   ```bash
   glab mr view <MR_IID>
   glab api projects/:id/merge_requests/<MR_IID>/discussions
   ```

2. **Identify unreplied comments** — filter for discussions where:
   - First note author ≠ your username
   - First note is not a system note  
   - No reply from your username exists in the thread

3. **Fix the code** based on reviewer feedback.

4. **Commit with a descriptive message** referencing what was fixed.

5. **Reply to each resolved discussion** with the commit SHA:
   ```bash
   glab api -X POST projects/:id/merge_requests/<MR_IID>/discussions/<DISC_ID>/notes -f body="Fixed in <commit_sha>"
   ```

6. **Push the branch**:
   ```bash
   git push origin <BRANCH_NAME>
   ```

7. **Optionally resolve the discussion** if appropriate:
   ```bash
   glab api -X PUT projects/:id/merge_requests/<MR_IID>/discussions/<DISC_ID> -f resolved=true
   ```

## Additional glab Commands

### List all merge requests

```bash
glab mr list
```

### View MR diff

```bash
glab mr diff <MR_IID>
```

### Approve an MR

```bash
glab mr approve <MR_IID>
```

### Merge an MR

```bash
glab mr merge <MR_IID>
```

### Close an MR

```bash
glab mr close <MR_IID>
```

## Project Info

- **GitLab host**: `it-forge.coface.dns` (self-hosted)
- **Project path**: auto-detected from `git remote get-url origin`
- **API base**: `https://it-forge.coface.dns/api/v4`
- **Authentication**: Managed by glab (stored in `~/.config/glab-cli/config.yml`)

## Tips

- Use `glab api` for direct REST API calls when high-level commands don't provide enough control
- The `:id` in API paths is automatically substituted with the current project's ID
- Add `--paginate` flag to glab commands to fetch all pages of results
- Use `jq` to parse JSON output: `glab api projects/:id/merge_requests/<MR_IID>/discussions | jq .`
