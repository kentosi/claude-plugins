# claude-plugins

Claude Code plugins, published as the `kentosi` marketplace.

| Plugin | What it does |
|---|---|
| [`trunk-threads`](plugins/trunk-threads) | Keeps a project's main conversation in `TRUNK.md` and side discussions in `threads/`, with `/thread`, `/return`, `/trunk`, `/threads` and `/trunk-init`, plus `/trunk-view`, a web page of the trunk and its threads. |

## Install

Run this inside each project that should use a plugin:

```
claude plugin install trunk-threads --marketplace kentosi/claude-plugins --scope project
```

It adds the `kentosi` marketplace on first use and writes
`"enabledPlugins": { "trunk-threads@kentosi": true }` to the project's
`.claude/settings.json`, which you commit. Projects without that setting don't
get the plugin.

## Updating

Change the plugin, bump `version` in its `.claude-plugin/plugin.json`, and push.
Then on each Mac:

```
/plugin marketplace update kentosi
```
