# GitLab Merge Request Skill for GitHub Copilot

A VS Code GitHub Copilot skill for interacting with self-hosted GitLab instances to manage Merge Requests (MRs). This skill enables you to read MR comments, reply to discussions, resolve threads, and manage your GitLab workflow directly through Copilot using the `glab` CLI.

## Features

- 📖 Read MR details, comments, and threaded discussions
- 💬 Reply to reviewer comments and discussion threads
- ✅ Resolve discussion threads
- 🚀 Push changes and manage MR lifecycle
- 🔍 Filter and identify unreplied reviewer comments
- 🤖 Automate MR review workflows with AI assistance

## Prerequisites

### 1. Install glab CLI

**glab** is the official GitLab CLI tool. Download and install it from the official releases page:

🔗 **[GitLab CLI Releases](https://gitlab.com/gitlab-org/cli/-/releases)**

#### Installation Methods

**Linux (without sudo):**

```bash
# Download and extract to ~/.local/bin
cd /tmp
wget https://gitlab.com/gitlab-org/cli/-/releases/v1.90.0/downloads/glab_1.90.0_linux_amd64.tar.gz
tar -xzf glab_1.90.0_linux_amd64.tar.gz
mkdir -p ~/.local/bin
mv glab ~/.local/bin/
chmod +x ~/.local/bin/glab

# Make sure ~/.local/bin is in your PATH
export PATH="$HOME/.local/bin:$PATH"
```

**macOS (Homebrew):**

```bash
brew install glab
```

**Windows (Scoop):**

```powershell
scoop install glab
```

**Verify installation:**

```bash
glab version
```

### 2. Authenticate with GitLab

After installing glab, authenticate with your GitLab instance:

```bash
glab auth login --hostname your-gitlab-instance.com
```

For self-hosted GitLab:

```bash
glab auth login --hostname it-forge.coface.dns
```

You'll need a GitLab Personal Access Token with these scopes:
- `api` - For reading/writing MR comments
- `write_repository` - For pushing code

**Generate a token:**
1. Go to your GitLab instance → User Settings → Access Tokens
2. Create a new token with `api` and `write_repository` scopes
3. Copy the token and use it during `glab auth login`

**Verify authentication:**

```bash
glab auth status
```

### 3. Install the Skill

Copy the skill directory to your project's `skills/` folder:

```
your-project/
├── skills/
│   └── gitlab-mr/
│       ├── SKILL.md
│       ├── README.md
│       └── scripts/
│           └── gitlab_api.py
```

Optionally, add the agent to automate MR review workflows:

```
your-project/
├── agents/
│   └── gitlab-mr-updator.agent.md
```

Or reference it in your VS Code settings/workspace configuration.

## Usage

Once installed, the skill is automatically available in GitHub Copilot. Trigger it by mentioning GitLab MR-related tasks in your prompts.

### Example Prompts

**Read MR discussions:**
> "Show me all discussions on MR 42"

**Reply to reviewer comments:**
> "Reply to discussion abc123 on MR 42 saying 'Fixed in commit xyz'"

**Identify unreplied comments:**
> "Find all unreplied reviewer comments on MR 42"

**Fix MR review feedback:**
> "Fix the review comments on MR 42"
> 
> (This will invoke the `gitlab-mr-updator` agent if configured)

**Resolve discussions:**
> "Resolve discussion abc123 on MR 42"

**Push and update:**
> "Push my changes to the MR branch"

## Commands Reference

The skill uses these glab commands under the hood:

### View MR Details

```bash
glab mr view <MR_IID>
```

### List Comments

```bash
glab mr note list <MR_IID>
```

### View Discussions (Threaded)

```bash
glab api projects/:id/merge_requests/<MR_IID>/discussions
```

### Reply to Discussion

```bash
glab api -X POST projects/:id/merge_requests/<MR_IID>/discussions/<DISCUSSION_ID>/notes \
  -f body="Your reply here"
```

### Add Top-Level Comment

```bash
glab mr note <MR_IID> -m "Your comment"
```

### Resolve Discussion

```bash
glab api -X PUT projects/:id/merge_requests/<MR_IID>/discussions/<DISCUSSION_ID> \
  -f resolved=true
```

### List All MRs

```bash
glab mr list
```

### Approve MR

```bash
glab mr approve <MR_IID>
```

### Merge MR

```bash
glab mr merge <MR_IID>
```

## Agent: gitlab-mr-updator

The `gitlab-mr-updator` agent (located at `agents/gitlab-mr-updator.agent.md`) automates the entire MR review response workflow:

1. **Reads MR discussions** - Fetches all threaded discussions from the MR
2. **Identifies unreplied comments** - Filters for comments from reviewers that need responses
3. **Classifies comments** - Determines which comments are fixable code changes vs. discussion-only
4. **Fixes code** - Implements the requested changes in the codebase
5. **Commits changes** - Creates descriptive commits for each fix
6. **Replies to reviewers** - Adds replies to discussion threads with commit references
7. **Pushes changes** - Pushes the updated branch to GitLab

**To use the agent:**
> "Fix the review comments on MR 42"

## Typical Workflow

1. **Review discussions** - Copilot fetches all threaded discussions
2. **Identify unreplied comments** - AI filters for comments needing responses
3. **Fix code** - Make changes based on feedback
4. **Commit changes** - Create descriptive commits
5. **Reply to reviewers** - Copilot replies to each thread with commit references
6. **Push changes** - Push updated branch
7. **Resolve threads** - Mark discussions as resolved

## Configuration

The skill automatically:
- Detects your GitLab project from `git remote get-url origin`
- Uses glab's stored authentication (in `~/.config/glab-cli/config.yml`)
- Works with self-hosted GitLab instances

No additional configuration needed!

## Customization

You can customize the skill by editing `SKILL.md` to:
- Add custom workflows
- Modify command patterns
- Add project-specific conventions
- Integrate with other tools

## Troubleshooting

**"Not logged in" error:**
```bash
glab auth login --hostname your-gitlab-instance.com
```

**"Project not found" error:**
- Ensure you're in a git repository
- Check that `git remote get-url origin` points to GitLab

**API errors:**
- Verify your token has the required scopes
- Check token hasn't expired

**Self-signed certificates:**
- glab may need certificate configuration for self-hosted instances
- Set `GIT_SSL_NO_VERIFY=1` environment variable if needed (development only)

## Related Tools

- **glab CLI Documentation**: [docs.gitlab.com/ee/editor_extensions/gitlab_cli](https://docs.gitlab.com/ee/editor_extensions/gitlab_cli/)
- **GitLab API**: [docs.gitlab.com/ee/api](https://docs.gitlab.com/ee/api/)
- **GitHub Copilot Skills**: [code.visualstudio.com/docs/copilot](https://code.visualstudio.com/docs/copilot)

## Contributing

Contributions welcome! Please:
1. Test changes with your GitLab instance
2. Update documentation as needed
3. Follow the existing skill structure

## License

This skill is provided as-is for use with GitHub Copilot and GitLab workflows.

## Support

For issues:
- **glab CLI**: [GitLab CLI Issues](https://gitlab.com/gitlab-org/cli/-/issues)
- **This skill**: Open an issue in your repository

---

**Made for developers who want to streamline GitLab MR workflows with AI assistance! 🚀**
