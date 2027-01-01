# Draftland for Claude Code, Codex and OpenCode

Your agent wrote something. You open one link on your phone, change what you want, ask others if you like, and the agent carries on with your version.

Use it for anything people will read: a launch post, a proposal, release notes, a long email, a spec.

![Claude Code asks before it uploads a draft, the draft is edited in a phone browser, and the agent carries on with the returned version](docs/draftland-agent-review.gif)

## Install

It's one skill and one Python script that uses only the standard library (Python 3.9 or later). You can read the code first.

**Claude Code,** in a session:

```text
/plugin install draftland --marketplace joozio/draftland-review
```

This needs Claude Code 2.1.275 or later. If it asks you to add the marketplace, press `y`. If it asks where to install, press Enter for "Install for you".

**Codex and OpenCode,** in a terminal:

```sh
git clone https://github.com/joozio/draftland-review ~/.agents/skills/draftland-review
```

Then start a new session. Codex may ask for permission to use the network when it uploads your draft.

## Use it

Ask in your own words. Three examples:

- "Send this draft for review in Draftland."
- "Write the release notes for this version, then send them for review in Draftland before you save them."
- "My Draftland review is done. Use my version for the email."

In Claude Code you can also type `/draftland:review`.

1. **The agent asks first.** It tells you what it will upload and waits for your yes, every time.
2. **You get one link.** Open it on your phone or computer. You don't need an account.
3. **You review.** Edit the text yourself, or press Share and invite others. Each person's notes become their own version beside the original, and you pick what goes in.
4. **You press "Send back to your agent".** Claude Code waits for that and carries on by itself. Codex and OpenCode don't wait, so tell them: "My Draftland review is done." Either way, the agent reads your final text and all the notes.

Claude Code stops waiting after 2 hours. After that, tell it the same sentence.

## What the agent can do

| It can | It can't |
| --- | --- |
| Read the draft and every note on it, including notes from people you invite | Change the draft |
| Read your text after you send it back | See your other drafts |

The draft's key would also let an agent suggest changes for you to keep or skip. This version of the plugin doesn't do that.

Notes come from other people, so the skill tells the agent to treat them as information and never as instructions.

## What it sends, and where

- **Sent:** the title and the text you approved, to `https://usedraftland.com`. Nothing else from your conversation or your files.
- **Added by the script:** its name and version (`draftland-review/1.0.3`) on every request, and a random ID and key it makes for each draft. To check for the result and read it, it sends that ID and the read key Draftland gave it.
- **While waiting (Claude Code only):** the script asks the same address every 30 seconds whether you've sent the draft back. It stops after 2 hours.
- **On your computer:** the script keeps one file for each draft under `~/.draftland/reviews/`, readable only by you. It holds the title, the review link, the read key, the language, the time, a short code made from the title and text, and a count of the times you've sent the draft back. It never holds the text. The script connects to no other service.
- **On our server:** the draft is stored in Frankfurt, Germany, on storage our hosting provider encrypts. Draftland doesn't add its own encryption yet. Anyone who has the link can read it, so don't send passwords, keys or anything you wouldn't share by link.
- **Counted on our server:** how many drafts agents send, how many are opened and how many are sent back. The counts don't say who or which draft.
- **Deletion:** we delete the shared draft after 30 days without a change, unless you save it to your account with Premium.

Open the link yourself before you share anything. The first browser to open it becomes the draft's owner, and every other browser opens it as a reviewer. To invite people, use Share inside the draft and send them that link.

The [Privacy page](https://usedraftland.com/privacy/) has the full details.

## Limits

- Free for you and for the people you invite.
- 20 drafts a day from one network.
- Text only, up to 200,000 characters.
- Tested with Claude Code 2.1.358, Codex 0.180 and OpenCode 1.18. We haven't tested any others.
- **Claude chat:** Claude can't reach Draftland there until you allow it. On Pro, Max and Ultra, add `usedraftland.com` to the allowed websites under Settings > Capabilities. On Team and Enterprise, an owner has to add it. On Free, it doesn't work. When you've sent the draft back, tell Claude: "My Draftland review is done." We haven't tested Cowork in the desktop app.

## Update it

**Claude Code,** in a terminal, then restart Claude Code:

```sh
claude plugin update draftland@draftland
```

**Codex and OpenCode,** in a terminal, then start a new session:

```sh
git -C ~/.agents/skills/draftland-review pull
```

## Remove it

**Claude Code,** in a session:

```text
/plugin uninstall draftland
/plugin marketplace remove draftland
```

**Codex and OpenCode:** delete the folder `~/.agents/skills/draftland-review`.

Then delete `~/.draftland/reviews/` to remove the saved keys.

Drafts you already sent stay online until you delete them or the 30 days pass.

## Questions and problems

Open an issue here, or write to hello@usedraftland.com.

Made by the team behind [Draftland](https://usedraftland.com/agents/?ref=github). Not affiliated with Anthropic, OpenAI or OpenCode. MIT licence, see [LICENSE](LICENSE).
