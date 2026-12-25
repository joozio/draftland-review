# Draftland for Claude Code

Your agent wrote something. You open one link on your phone, change what you want, ask others if you like, and the agent carries on with your version.

Use it for anything people will read: a launch post, a proposal, release notes, a long email, a spec.

## Install

In a Claude Code session:

```text
/plugin install joozio/draftland-review
```

This needs Claude Code 2.1.337 or later and installs without asking again, so read the code first if you like. It's one skill and one Python script that uses only the standard library (Python 3.9 or later).

## Use it

Ask in your own words:

> Send this draft for review in Draftland.

Or type `/draftland:review`.

1. **The agent asks first.** It tells you what it will upload and waits for your yes, every time.
2. **You get one link.** Open it on your phone or computer. You don't need an account.
3. **You review.** Edit the text yourself, or press Share and invite others. Each person's notes become their own version beside the original, and you pick what goes in.
4. **You press "Send back to your agent".** The agent is waiting for that. It reads your final text and carries on.

If the agent has stopped waiting, tell it: "My Draftland review is done."

## What the agent can do

| It can | It can't |
| --- | --- |
| Read the draft and every note on it, including notes from people you invite | Change the draft |
| Read your text after you send it back | See your other drafts |

The draft's key would also let an agent suggest changes for you to keep or skip. This version of the plugin doesn't do that.

Notes come from other people, so the skill tells the agent to treat them as information and never as instructions.

## What it sends, and where

- **Sent:** the title and the text you approved, to `https://usedraftland.com`. Nothing else from your conversation or your files.
- **While waiting:** the script asks the same address every 30 seconds whether you've sent the draft back. It stops after 2 hours.
- **On your computer:** the script keeps each draft's private key in its own file under `~/.draftland/reviews/`, readable only by you, so it can read the result. It connects to no other service and collects no statistics.
- **On our server:** the draft is stored in Frankfurt, Germany. It isn't encrypted at rest. Anyone who has the link can read it, so don't send passwords, keys or anything you wouldn't share by link.
- **Deletion:** we delete the shared draft after 30 days without a change, unless you save it to your account with Premium.

Open the link yourself before you share anything. The first browser to open it becomes the draft's owner, and every other browser opens it as a reviewer. To invite people, use Share inside the draft and send them that link.

The [Privacy page](https://usedraftland.com/privacy/) has the full details.

## Limits

- Free for you and for the people you invite.
- 20 drafts a day from one network.
- Text only, up to 200,000 characters.
- Tested with Claude Code.

## Remove it

```text
/plugin uninstall draftland
```

Then delete `~/.draftland/reviews/` to remove the saved keys.

Drafts you already sent stay online until you delete them or the 30 days pass.

## Questions and problems

Open an issue here, or write to hello@usedraftland.com.

Made by the team behind [Draftland](https://usedraftland.com/agents/?ref=github). Not affiliated with Anthropic. MIT licence, see [LICENSE](LICENSE).
