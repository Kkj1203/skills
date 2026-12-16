# unilog-sdlc-skills

This repository contains the Claude skills for the AI-native SDLC at Unilog. All teams in the organization can use these skills.

## Install

> **Note for Windows users:** On Windows, use the Claude Code CLI. The Claude Code desktop app has some known problems with these skills. Support for the desktop app will be available soon.

This repository is a plugin marketplace with the name `unilog-sdlc-skills`. The marketplace contains one plugin, `sdlc-skills`. This plugin contains all the skills.

### Before you install

Claude Code reads this repository with git, and it does not ask for credentials. Thus git must read the repository without a prompt. To make sure that git can read the repository, run this command:

```bash
GIT_TERMINAL_PROMPT=0 git ls-remote https://hub.cimm2.com/unilog-sdlc-skills/unilog-sdlc-skills.git HEAD
```

If the command shows a commit hash, go to the next step.

If the command fails, do these steps:

1. In hub.cimm2.com, create a personal access token: Avatar → Edit profile → Access tokens. Select the `read_repository` scope.
2. In your terminal, run this command:

   ```bash
   git ls-remote https://hub.cimm2.com/unilog-sdlc-skills/unilog-sdlc-skills.git HEAD
   ```

3. When git asks for credentials, enter your GitLab username. Then enter the token as the password. Your git credential helper keeps the token.
4. Run the first command again. Make sure that it shows a commit hash.

### Install the plugin

In your terminal, run these commands:

```bash
claude plugin marketplace add https://hub.cimm2.com/unilog-sdlc-skills/unilog-sdlc-skills.git
claude plugin install sdlc-skills@unilog-sdlc-skills
claude plugin list
```

The output of `claude plugin list` must show `sdlc-skills@unilog-sdlc-skills`.

In a Claude Code session, you can use these commands instead:

```
/plugin marketplace add https://hub.cimm2.com/unilog-sdlc-skills/unilog-sdlc-skills.git
/plugin install sdlc-skills@unilog-sdlc-skills
```

If you use SSH keys for GitLab, use this command to add the marketplace:

```bash
claude plugin marketplace add git@hub.cimm2.com:unilog-sdlc-skills/unilog-sdlc-skills.git
```

Keep `.git` at the end of the URL. If the URL does not end with `.git`, Claude Code does not clone the repository and the installation fails.

### Update the plugin

To get the latest version of the skills, run this command:

```bash
claude plugin marketplace update unilog-sdlc-skills
```

### Remove the plugin

To remove the plugin, run this command:

```bash
claude plugin uninstall sdlc-skills@unilog-sdlc-skills
```

### Enable the plugin for a project

To enable the plugin for all users of a project, add this configuration to the `.claude/settings.json` file of the project. Then commit the file.

```json
{
  "extraKnownMarketplaces": {
    "unilog-sdlc-skills": {
      "source": {
        "source": "git",
        "url": "https://hub.cimm2.com/unilog-sdlc-skills/unilog-sdlc-skills.git"
      }
    }
  },
  "enabledPlugins": { "sdlc-skills@unilog-sdlc-skills": true }
}
```

This configuration applies only to users who trust the project folder. The configuration enables the plugin, but it does not download the plugin. Each user must run this command one time:

```bash
claude plugin install sdlc-skills@unilog-sdlc-skills --scope project
```

## Skill sequence

Use the skills in this sequence:

| Step | Skill | Command | Function |
|---|---|---|---|
| 1 | `glab-setup` | `/sdlc-skills:glab-setup` | Connects your computer to GitLab. |
| 2 | `bootstrap-docs` | `/sdlc-skills:bootstrap-docs` | Prepares a repository for work by agents. |
| 3 | `grill` | `/sdlc-skills:grill` | Gets answers to the open questions from a human expert. |
| 4 | `create-spec` | `/sdlc-skills:create-spec` | Writes the spec for a change before the implementation. |
| 5 | — | — | Implementation of the merged spec. |
| 6 | `challenge-mr` | `/sdlc-skills:challenge-mr` | Challenges a merge request or your own changes before the merge. |

The plugin name is the prefix of each command. Claude also starts a skill automatically when your request agrees with the description of the skill.

## Skill descriptions

### glab-setup

[`skills/glab-setup/SKILL.md`](skills/glab-setup/SKILL.md)

Installs the GitLab CLI (`glab`) on macOS or Windows. Then it logs `glab` in to gitlab.com or to a self-managed GitLab instance, for example hub.cimm2.com. It keeps the token in the keyring of the operating system. Then it makes sure that `glab` and git can connect to the host. After this setup, agents can commit, push, open merge requests and read review comments.

Use this skill in these conditions:

- `glab` is not installed or not logged in.
- A `glab` or git command fails with an authentication error.
- Someone asks to set up the GitLab CLI, connect to GitLab, or prepare a computer for GitLab work.

### bootstrap-docs

[`skills/bootstrap-docs/SKILL.md`](skills/bootstrap-docs/SKILL.md)

Prepares a code repository for work by Claude and other agents. The skill examines the repository and writes these files:

- A root `CLAUDE.md`
- A `CLAUDE.md` for each folder that needs one
- An organized `docs/` folder
- Deny rules for secrets and live systems in `.claude/settings.json`
- `docs/OPEN_QUESTIONS.md`, with each fact that the skill cannot verify from the code

The skill works on legacy repositories and on new repositories. Use this skill in these conditions:

- Someone wants to document a repository for Claude or for other agents.
- Someone wants to create or improve a `CLAUDE.md`.
- Someone wants to onboard a repository or reorganize the docs of a repository.
- Someone wants to find hardcoded secrets before agents work in a repository.

### grill

[`skills/grill/SKILL.md`](skills/grill/SKILL.md)

Asks a human expert a series of questions and changes uncertainty into specific, recorded answers. The skill asks one question at a time. For each question, it gives its evidence and its best guess. If an answer is too vague for an agent to act on, the skill asks again. The skill writes each answer into the correct file immediately.

In a git repository, the first question is always the primary development branch. The skill records the answer in the `## Branches` section of the root `CLAUDE.md`.

Use this skill in these conditions:

- A list of open questions needs answers from an expert, for example `docs/OPEN_QUESTIONS.md` from `bootstrap-docs`.
- Someone says "grill me" or "interview me", or wants to stress-test a plan, a design or a PRD.
- Someone wants to record the knowledge of a module owner.
- An agent needs several decisions that only a human owner can make.

Do not use this skill for a single clarifying question. Ask that question directly.

### create-spec

[`skills/create-spec/SKILL.md`](skills/create-spec/SKILL.md)

Creates or changes engineering specs and opens a merge request for each spec. In the AI-native SDLC at Unilog, a merged spec is the contract for the implementation. A human or a coding agent can do the implementation. All output of the skill follows ASD-STE100 Simplified Technical English.

Use this skill in these conditions:

- Someone wants to specify, design or scope a feature, bug fix, refactor, migration or integration before they write code.
- Someone wants to change a Jira ticket, a PRD, an Outline document, a Slack thread or a rough idea into a spec.
- Someone asks for a design document, a tech spec, an RFC or a plan before the build.

The word "spec" is not necessary. For example, "Let us think about how to add X before we write the code" also starts the skill.

Do not use this skill to implement an approved spec, except to change that spec. Do not use it for review comments after the merge request is open.

### challenge-mr

[`skills/challenge-mr/SKILL.md`](skills/challenge-mr/SKILL.md)

Challenges a GitLab merge request or a local branch. The skill finds the problems that implementations frequently miss, for example idempotency, retries, race conditions, partial failure, timeouts, migrations, backward compatibility and tests for failure paths. It raises only the problems that apply to the change. Each challenge has `file:line` evidence and a suggested fix. If the skill finds a spec for the change, it also compares the change with the spec.

The skill has two modes:

- **Challenge a merge request:** The skill writes draft review comments. It posts a comment only after a human approves it.
- **Self-review:** The skill goes through each challenge with the author. It does not post anything.

The skill does not approve or merge a merge request. Use this skill in these conditions:

- Someone says "challenge this MR", "review MR !123", "self-review my changes", "what am I missing" or "poke holes in this".
- Someone asks for a critical review before the merge.

## Layout

```
.claude-plugin/
  marketplace.json  # the "unilog-sdlc-skills" marketplace, with a list of its plugins
  plugin.json       # the "sdlc-skills" plugin (the root of the repository is the plugin)
skills/
  <skill-name>/
    SKILL.md        # frontmatter (name, description) and instructions
    references/     # documents that the skill reads when it needs them (optional)
    scripts/        # helper scripts (optional)
```

## Contribute

To add or change a skill, obey these rules:

1. Put each skill in its own folder in `skills/`.
2. Give the folder the same name as the `name:` field in `SKILL.md`.
3. Keep `SKILL.md` short. Put long reference material in `references/`.
4. From the root of the repository, run `claude plugin validate .`.
5. Open a merge request against `main`.

The validation shows a warning because `plugin.json` has no `version` field. This warning is correct. Without a `version` field, each installation gets the latest commit on `main`.
