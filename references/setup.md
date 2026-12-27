# First run

This happens once. Keep it to one short question, then go on with what the user asked. If nobody can answer, such as in an automated run, skip this file and use the defaults.

## 1. Check how JDD is installed

Look for `~/.agents/skills/jdd/SKILL.md`, the global copy.

- **It exists:** do not ask anything and do not install again. Go to step 2.
- **It does not exist:** JDD only works in this tool or this project. Ask: "JDD is only installed here. Do you want it in all your AI tools?" If they say yes, run:

```
npx -y skills add Ezefalcon/jdd -g -y -a universal claude-code antigravity
```

Leave out `claude-code` if JDD is installed as a Claude Code plugin, because Claude would load it twice. If JDD was installed only in this project, say that the project copy can now be removed with `npx skills remove jdd`, but do not remove it.

Never run the install over a global copy that already exists.

## 2. Create the helper agents for Antigravity

If `~/.gemini/config` exists, run `python SKILL_DIR/scripts/antigravity.py install`. Antigravity may need a restart to see them.

## 3. Create the settings file

Copy `assets/settings.md` to `~/.agents/jdd.md` without changing it. Tell the user in one line that they can edit that file, or just ask you to change how JDD works. The file also marks the setup as done, so create it even if they said no.
