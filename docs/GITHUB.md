# Connect the local project to GitHub

Git records changes locally. GitHub stores a remote copy. A commit is a saved change. A push sends commits to the remote. A pull request (PR) proposes merging one branch into another.

## Option A · New repository from VS Code

1. Open the extracted patchwise folder. Confirm the terminal shows gate.py in `dir` on Windows or `ls` on Fedora. Run `git --version`. If Git is missing, install it and restart VS Code.
2. Run `git rev-parse --show-toplevel` before initializing. If Git finds an existing repository, the path should be the inner folder that contains `gate.py`. If it shows a parent folder, open the inner `patchwise` folder before using Source Control. Initialize with **Ctrl+Shift+G → Initialize Repository** only if the inner folder has no repository of its own. In a new repository, use `git branch -M main` after the first commit if the branch is named differently.
3. If Git requests an identity, run the following **inside the initialized folder**. Replace both example values. Use your verified GitHub email or the private noreply address shown under GitHub Settings → Emails. These commands apply only to this repository.

```sh
git config user.name "Your Name"
git config user.email "YOUR_VERIFIED_OR_NOREPLY_EMAIL"
```

4. In Source Control review the file list. Stage the project files using **+**. Exclude secrets, real security reports, the ZIP, generated reports and local environments. Include the hidden .github and .vscode folders. Set the message to `chore: initialize PATCHWISE demo` and choose **Commit**.
5. Press **Ctrl+Shift+P** and run **Publish to GitHub**. Sign in using the browser and authorize VS Code. Choose your account, name the repository **patchwise** and select **Private**. Choose another unused name if necessary. You can review it before making it public.
6. Run `git remote -v` to verify origin points to your repository. Run `git status` and check the branch and working tree. On GitHub open **Actions → PATCHWISE**. Both **tests** and **demo-policy** should be green. If there is no run, check that Actions is enabled, the YAML is in .github/workflows and your account has runner access.

## Option B · Terminal, new repository

Use this instead of Option A. Requires [GitHub CLI](https://cli.github.com/). Choose HTTPS and browser login. Accept Git authentication configuration if offered. Complete the identity step above if needed after git init.

```sh
git init -b main
git add .
git status
git diff --cached --stat
```

Review the staged files before continuing. Then run the following.

```sh
git commit -m "chore: initialize PATCHWISE demo"
gh auth login --web --git-protocol https
gh repo create patchwise --private --source=. --remote=origin --push
git remote -v
git status
```

## If the remote already exists

For an **empty** repository, make the local commit and then use these commands instead of publishing. Replace YOUR_USERNAME. Check `git remote -v` first. If origin already points to the right place, skip the add command.

```sh
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/patchwise.git
git push -u origin main
```

For a **non-empty** repository, clone it into a fresh directory first. Create a branch and copy in the extracted project files, reviewing any filename conflicts. Keep the clone's .git folder. Commit your changes and create a PR. Avoid force pushing over existing history.

## Day 8 · Show a failed check and a fix

[PR #1 and both check results](EVIDENCE.md#day-08-verification) record the original exercise. It started with fictional version 0.9 and merged version 1.0. Current main already contains the corrected report.

To repeat the exercise, begin on a clean, up-to-date main branch. Choose an unused branch name. After copying the corrected fixture in the second step, change only the fictional calendar version in `demo/candidate.json` to 1.1 so a visible diff remains. The advisory identity and MEDIUM severity stay the same.

```sh
git switch main
git pull --ff-only
git switch -c demo/repeat-review
```

Copy **only** the fictional input. PowerShell and Fedora use different commands. Pick one column.

| Stage | Windows PowerShell | Fedora Bash |
| --- | --- | --- |
| Introduce example | `Copy-Item examples/pull-request.json demo/candidate.json` | `cp examples/pull-request.json demo/candidate.json` |
| Apply fix later | `Copy-Item examples/after-fix.json demo/candidate.json` | `cp examples/after-fix.json demo/candidate.json` |

First run the **introduce** command. Run the Check candidate task and expect BLOCK. Rerun the dashboard task. Commit the fictional input.

```sh
git add demo/candidate.json
git commit -m "demo: show a new high severity finding"
git push -u origin demo/repeat-review
```

Open GitHub → **Pull requests → New pull request**. Set base to main and compare to demo/repeat-review. Create the PR. Wait for the two checks. Tests should pass while demo-policy fails. Save the link or screenshot before making the fix. Both push and pull_request events can start runs.

Now run the **apply fix** command from the table. Expect PASS locally. Push to the same branch.

```sh
git add demo/candidate.json
git commit -m "demo: show the corrected dependency report"
git push
```

The PR updates automatically. Verify both checks are green, review the diff, and merge when ready. Then return to the terminal.

```sh
git switch main
git pull --ff-only
```

A failing check only enforces a merge restriction if a repository rule requires it. Where available, configure branch protection or a ruleset for main after the first successful run. Select the checks by their displayed names. This teaching workflow reads editable fixtures and code, so never rely on it for production enforcement.

## Daily Git loop

Create a branch for a specific change. Review `git diff`, test, stage the files you intended to change, commit, push and review the PR. After merging, update main. If login fails, use the VS Code Accounts menu to sign into the correct GitHub account and check your repository access. Never paste a token into project files, Git URLs, chat or screenshots.

[VS Code Git setup](https://code.visualstudio.com/docs/sourcecontrol/quickstart) · [Publish to GitHub](https://code.visualstudio.com/docs/sourcecontrol/repos-remotes) · [GitHub CLI](https://cli.github.com/manual/gh_repo_create) · [Required checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
