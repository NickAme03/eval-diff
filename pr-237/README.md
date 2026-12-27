# The pull request behind this eval

On 2026-07-31 a review bot flagged a bug on
[PR #237 of Claude-Code-Usage-Monitor](https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor/pull/237).
`reproduce.py` runs three versions of the same file on the same input: before
the PR, after the PR, and after the PR with the change the bot proposed.

| input | before | after | with the bot's fix |
|---|---|---|---|
| the same unreadable line, three times | 3 raw lines | 3 raw lines | 1 raw line |
| the same message, partial then complete | keeps the partial one | keeps the complete one | keeps the complete one |
| an unreadable line, the same message readable, another message | 2 messages | 2 messages | **0 messages** |
| a message, an unreadable line, the same message readable, another message | 3 messages | 3 messages | **1 message** |

The first row is the bug the bot found. It is real, and it is the same before
and after, so the PR did not introduce it.

The last two rows are the proposed fix. The key is already marked as seen, but it
is not in the dictionary yet, so the lookup raises `KeyError`. The program
catches it, logs a warning and gives up on the rest of the file.

These are small inputs written to show the behaviour. They say nothing about how
often it would happen on real logs.

## Run it

```
git clone https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor.git
pip install ./Claude-Code-Usage-Monitor
python reproduce.py Claude-Code-Usage-Monitor
```
