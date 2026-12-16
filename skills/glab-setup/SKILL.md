---
name: glab-setup
description: Installs and authenticates the GitLab CLI (glab) on macOS or Windows, for gitlab.com or a self-managed GitLab instance (such as hub.cimm2.com), then verifies that glab and git can reach it, so agents can later commit, push, open merge requests and read review comments. Use when glab is missing or not logged in, when a glab or git command fails with an authentication error, or when someone asks to "set up GitLab CLI", "connect to GitLab", "log in to gitlab", or prepare a machine for GitLab work.
---

# glab-setup

Sets up `glab` once per machine. It doesn't cover commits, MRs or review comments: once setup is done, use `git` and `glab` directly.

Target: the GitLab **host the current repo's remote points at** (gitlab.com or self-managed). Login is **browser (OAuth) on gitlab.com** and a **personal access token (PAT) on self-managed hosts**. By default glab writes the token **in plaintext** to its config file (`config.yml` in the `glab-cli` config folder). This skill always logs in with `--use-keyring`, which stores the token in the **OS keyring** instead: the macOS Keychain or the Windows Credential Manager.

In the commands below, `<host>` is that host. Never assume gitlab.com.

## Two flows: macOS and Windows

Most steps are the same on both. Where they differ, the step has a **macOS** and a **Windows** line. Follow only the one for this machine.

On Windows, Claude Code runs commands in **Git Bash**, so the bash syntax here (`[ -n … ]`, `VAR=value cmd`, `>/dev/null`) works unchanged. Only the tools around it differ:

| | macOS | Windows |
|---|---|---|
| Install glab | Homebrew | winget (or Scoop) |
| Finding glab after install | on PATH | often **not** on your PATH until Claude Code restarts; use the full path from step 1 |
| Token stored in (with `--use-keyring`) | macOS Keychain | Windows Credential Manager |
| git's usual existing helper | `osxkeychain` | `manager` (Git Credential Manager, which comes with Git for Windows) |
| Risk in the git test | password prompt in the terminal | GCM opens a **GUI login window** that you can't see or close |

## Rules

- **Never expose the token.** Don't ask the user to paste a token into chat. Don't run `glab auth status --show-token`. Don't print the values of `GITLAB_TOKEN`, `GITLAB_ACCESS_TOKEN` or `OAUTH_TOKEN`. Don't print lines from glab's config file; count them (step 4).
- **Always pass `--use-keyring` to `glab auth login`.** Without it, glab stores the token in plaintext in its config file.
- **Ask before you change the machine.** Get a yes before you install anything and before you change any global git config.
- **The user does the login.** Browser login waits for them; token login reads the token at an interactive prompt. You only tell them what to run.
- **Always pass `--hostname <host>`** to `glab auth` and `glab api`. Without it glab picks a host by its own rules, which may not be the one you mean.
- **On Windows, use the full glab path.** If step 1 found glab only by its full path, use that path (quoted) wherever this skill says `glab`: in your commands, in the commands you give the user, and in the git credential helper.
- **Finish steps 4 to 6 in the turn the user confirms login.** Do this even if the same message asks for another task. Start that task only after the Done report. If a step needs a change you must ask about, ask, and say setup is incomplete until it's done.
- **Never run a git network command that can wait for input.** It hangs your shell. Use the no-prompt prefix from step 5 on every `git ls-remote`, `git fetch` or `git push` you run during setup.

## Steps

Copy this checklist and tick it off:

```
- [ ] 1. Check current state, OS and host
- [ ] 2. Install glab
- [ ] 3. Log in (user runs it)
- [ ] 4. Verify glab
- [ ] 5. Check git HTTPS access
- [ ] 6. Check git identity
```

**1. Check current state, OS and host.** Run each and note the result. Skip any step that is already done.
```bash
uname -s
git remote -v
glab version
glab auth status
git --version
[ -n "${GITLAB_TOKEN}${GITLAB_ACCESS_TOKEN}${OAUTH_TOKEN}" ] && echo "token env var is set" || echo "no token env var"
```
*Windows only:* `glab version` above fails when glab is installed but not on your PATH. Also run this resolver. It checks PATH, then the two install locations:
```bash
GLAB=$(command -v glab 2>/dev/null)
L=$(cygpath -u "$LOCALAPPDATA")
for p in "$L/Programs/glab/glab.exe" "$L/Microsoft/WinGet/Links/glab.exe"; do
  [ -z "$GLAB" ] && [ -x "$p" ] && GLAB="$p"
done
if [ -n "$GLAB" ]; then "$GLAB" version; cygpath -m "$GLAB"; cygpath -w "$GLAB"; else echo "glab not found"; fi
```
Note both printed paths. Use the first form (`C:/…/glab.exe`) in bash and in the git helper. Use the second form (`C:\…\glab.exe`) in PowerShell commands you give the user. Shell variables may not carry over between your commands, so write the path out each time.

- **OS:** `Darwin` means macOS. `MINGW64_NT-…`, `MSYS_NT-…` or `CYGWIN_NT-…` means Windows. Use that flow from here on.
- **Host:** take `<host>` from the `origin` URL. If there is no GitLab remote, or the user wants a different host, ask which host. `<host>` is **self-managed** if it is anything other than `gitlab.com`.
- Tell the user which OS and host you found, and that steps 2, 3 and 5 depend on them.
- If a token env var is set, tell the user: it overrides the keyring login. Ask whether to keep it. Never print it.

**2. Install glab** (only if `glab version` failed). Ask first.

*macOS:*
```bash
brew install glab
glab version
```
If Homebrew is missing, stop and tell the user. Don't install Homebrew yourself.

*Windows:*
```bash
winget search glab
winget install --id glab.glab -e --source winget
```
Confirm the package ID from the `winget search` output before you install; use the one whose publisher is GitLab. If winget is missing, and `scoop --version` works, use `scoop install glab` instead. If neither is present, stop and tell the user. Don't install a package manager yourself.

After the install, run the step 1 resolver again. The winget package installs to `%LOCALAPPDATA%\Programs\glab\glab.exe`, and your PATH usually doesn't include it yet, so the resolver finds it by full path. Use that path from here on. Ask the user to restart Claude Code only if the resolver still prints `glab not found`.

**3. Log in.**

*gitlab.com:* ask the user to type this in the prompt:
```
! glab auth login --hostname gitlab.com --web --git-protocol https --use-keyring
```
On Windows, if glab was found only by full path, put the quoted `C:/…/glab.exe` path in place of `glab`. The `!` command runs in your session, which has the old PATH.
They sign in in the browser. 2FA works there. Wait for them to confirm.

*Self-managed host:* use a PAT. Don't try `--web`: it fails with `Set 'client_id' first` unless an admin has registered an OAuth app for glab on that instance. Tell the user to:
1. Create a token in `<host>`: Avatar → Edit profile → Access tokens. Scopes `api` and `write_repository`. Set an expiry date.
2. Run the login in their own terminal and choose **Token** when asked for the login method.
   - **macOS:** in any Terminal window:
     ```
     glab auth login --hostname <host> --git-protocol https --use-keyring
     ```
   - **Windows:** in any PowerShell window. Give the command with the full Windows path from step 1 filled in. It then works whether or not that window has the new PATH, so don't tell the user to open a new window:
     ```powershell
     & "C:\Users\<user>\AppData\Local\Programs\glab\glab.exe" auth login --hostname <host> --git-protocol https --use-keyring
     ```
3. Paste the token at glab's hidden prompt, never into chat.

Wait for them to confirm. Then continue with steps 4 to 6 in the same turn (see Rules).

**4. Verify glab.**

*macOS:*
```bash
glab auth status --hostname <host>
glab api --hostname <host> user | python3 -c "import json,sys; u=json.load(sys.stdin); print(u['username'], u.get('email') or '')"
```

*Windows:* `python3` is often missing or a Microsoft Store placeholder, so don't pipe to it. Read `username` and `email` from the raw JSON:
```bash
glab auth status --hostname <host>
glab api --hostname <host> user
```

Then check that glab's config file holds no token. This prints only a count per file, never the token:
```bash
for f in "${GLAB_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/glab-cli}/config.yml" "${LOCALAPPDATA:+$(cygpath -u "$LOCALAPPDATA" 2>/dev/null)/glab-cli/config.yml}"; do
  [ -f "$f" ] && echo "$f: $(grep -cE '^[[:space:]]*[a-z0-9_]*token:[[:space:]]*"?[^"[:space:]]' "$f") token line(s)"
done
```
If any count is above 0, the token is stored in plaintext. Tell the user, and ask them to run the step 3 login again with `--use-keyring`. If the count stays above 0 after that, report it in the Done block. Don't edit the config file yourself.

Pass = status shows logged in to `<host>`, the username is the user's, and no config file has a token line. Report the username back.

**5. Check git HTTPS access.** Test first. Git may already have working credentials from a system-wide helper (`osxkeychain` on macOS, `manager` on Windows).

Test with an **HTTPS URL**, `<https-url>`. If `origin` is already HTTPS, use it. If `origin` is SSH (`git@<host>:<path>.git` or `ssh://…`), build `https://<host>/<path>.git` from it and test that. Testing the SSH URL checks SSH, and it can hang on a host-key or passphrase prompt that the prefixes below don't stop. If `origin` is SSH, also tell the user that their pushes use SSH keys, which this skill doesn't set up.

Use the no-prompt prefix for this OS:

*macOS:*
```bash
GIT_TERMINAL_PROMPT=0 git ls-remote <https-url> HEAD
```

*Windows:* `GIT_TERMINAL_PROMPT=0` stops terminal prompts only. Git Credential Manager can still open a GUI login window that you can't see, and the command waits on it. `GCM_INTERACTIVE=never` stops that:
```bash
GCM_INTERACTIVE=never GIT_TERMINAL_PROMPT=0 git ls-remote <https-url> HEAD
```

- **It prints a commit hash:** git already works. Don't add a helper. Find which one is in use for the report:
  ```bash
  git config --show-origin --get-all credential.helper
  git config --global --get-all credential.https://<host>.helper
  ```
- **It fails:** check whether glab provides a git credential helper. `glab auth --help` doesn't list this subcommand, so don't rely on the help text. Test it directly:
  ```bash
  glab auth git-credential --help >/dev/null 2>&1 && echo "available" || echo "not available"
  ```
  On Windows, if glab was found only by full path, run this test with the quoted `C:/…/glab.exe` path in place of `glab`.

  If it is available, ask, then set it as the helper for `<host>` only, and run the step 5 test again. The empty first value stops the system-wide helper (`osxkeychain` or `manager`) from also answering for this host.

  *macOS:*
  ```bash
  git config --global credential.https://<host>.helper ''
  git config --global --add credential.https://<host>.helper '!glab auth git-credential'
  ```
  *Windows:* write the full `C:/…/glab.exe` path from step 1 into the helper. git starts the helper from its own environment, which may not have glab on PATH. With a bare `glab`, the helper fails, and because the empty value removed `manager` for this host, nothing answers. git runs `!` helpers through its bundled shell, so the quoted path works from Git Bash, PowerShell and cmd:
  ```bash
  git config --global credential.https://<host>.helper ''
  git config --global --add credential.https://<host>.helper '!"C:/Users/<user>/AppData/Local/Programs/glab/glab.exe" auth git-credential'
  ```
  If glab is later moved or reinstalled to a different folder, this helper must be updated.
  If it is not available, tell the user. Their options are SSH keys with `--git-protocol ssh`, or the existing system helper with a personal access token: `osxkeychain` on macOS, Git Credential Manager on Windows. Let them choose.

**6. Check git identity.** Commits need it.
```bash
git config --global user.name
git config --global user.email
```
If either is empty, ask the user for the value. Never guess it from the glab username. Then set it with `git config --global user.name "<name>"` / `user.email "<email>"`. The email should be one their GitLab account knows, or commits won't link to their profile.

## Done

Report in one short block:
- OS, glab version, logged-in username, host, login method (browser or PAT)
- token storage: keyring, or a plaintext token line still found in the config file
- git credential method actually in use (existing helper kept, glab helper added, keyring token, or SSH)
- git identity (name and email)
- anything skipped and why

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Set 'client_id' first` on `--web` | Self-managed host with no OAuth app for glab. Use the PAT login in step 3. |
| `401 Unauthorized` / "token expired" | User re-runs the step 3 login (with a new PAT on self-managed). |
| Wrong account shown | `glab auth logout --hostname <host>`, then step 3. |
| glab works but `git push` asks for a password | Step 5 isn't done, or the remote uses a different host. Check `git remote -v`. |
| A git command hangs with no output (Windows) | Git Credential Manager opened a login window. Ask the user to close it, then use the step 5 Windows prefix. |
| `glab: command not found` right after install (Windows) | PATH not refreshed. Run the step 1 resolver and use the full path it prints. Give the user the PowerShell login with that path. |
| Token line found in glab's config file | Login ran without `--use-keyring`. User re-runs the step 3 login with `--use-keyring`. |
| A token env var overrides the login | **macOS:** remove the `export GITLAB_TOKEN=…` line from the user's shell profile, if they agree. **Windows:** remove it under System Properties → Environment Variables, if they agree. Either way, a new terminal is needed afterwards. |
| Login opens no browser | Use the printed URL, or `--device` instead of `--web` (device flow). |
