# ZD Skills Collection

A collection of useful GitHub Copilot skills for developers. These skills extend GitHub Copilot's capabilities with domain-specific knowledge and workflows.

## Available Skills

### 🦊 [GitLab MR Management](gitlab-mr/README.md)

Interact with GitLab instances to manage Merge Requests directly through GitHub Copilot. Read comments, reply to discussions, resolve threads, and automate your MR review workflow.

**Key Features:**
- 📖 Read MR details and threaded discussions
- 💬 Reply to reviewer comments
- ✅ Resolve discussion threads
- 🚀 Automate MR review workflows
- 🔍 Filter unreplied comments

**Prerequisites:** [glab CLI](https://gitlab.com/gitlab-org/cli/-/releases), GitLab authentication

**[View Full Documentation →](gitlab-mr/README.md)**

---

## Installation

### Quick Start

1. Clone this repository:
   ```bash
   git clone <your-repo-url> ~/copilot-skills
   ```

2. Copy desired skills to your project:
   ```bash
   cp -r ~/copilot-skills/<skill-name> <your-project>/.github/skills/
   ```

3. Refer to individual skill READMEs for specific setup instructions.

### Global Installation (Optional)

To make skills available across all projects, you can configure VS Code to reference this repository globally. See [GitHub Copilot Skills Documentation](https://code.visualstudio.com/docs/copilot) for details.

## Usage

Once a skill is installed in your project, it's automatically available in GitHub Copilot. Trigger skills by mentioning relevant keywords in your prompts:

- **GitLab MR**: "Show me discussions on MR 42", "Reply to reviewer comments"
- More skills coming soon!

## Skill Structure

Each skill follows this structure:

```
skill-name/
├── README.md          # User-facing documentation
├── SKILL.md          # Skill definition for Copilot
└── scripts/          # Helper scripts (if needed)
```

## Contributing

Have a useful skill to share? Contributions are welcome!

1. Create a new skill directory
2. Include both `README.md` (for users) and `SKILL.md` (for Copilot)
3. Follow the existing skill structure
4. Submit a pull request

## Coming Soon

- 🐍 Python testing workflows
- 📊 Data pipeline helpers
- 🔍 Code review automation
- 🛠️ DevOps utilities

## Resources

- [GitHub Copilot Documentation](https://docs.github.com/en/copilot)
- [VS Code Copilot Skills](https://code.visualstudio.com/docs/copilot)
- [Skill Development Best Practices](https://code.visualstudio.com/docs/copilot/copilot-extensibility-overview)

## License

Skills are provided as-is for use with GitHub Copilot. Individual skills may have their own licensing terms.

## Support

For issues with specific skills, refer to the skill's README. For general questions, open an issue in this repository.

---

**Made by developers, for developers! 🚀**
