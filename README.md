# Cordee

Coding agents write code faster than a human can follow it. Cordee keeps the human roped to the agent: after each
batch, before the commit, it asks one question about what the batch does at the level of your intent, and now and
then a dive into one line drawn at random. When you lose track in a part of the code, the agent slows down there:
smaller batches, an announcement before it codes. When you follow, the rope gets slack.

Every measure is computed from git, with no token. The questions come from a fresh reviewer agent that never saw the
author's conversation. Nothing is written in your repo and nothing about you leaves your machine: state lives in
`~/.cordee/`. The design is in [docs/rope.md](docs/rope.md).

Status: 5.0 is under construction and not usable yet.

## Install

Not available yet. It will be `bin/cordee install`, which links the command and the agent skill in your home folder.

A repo on Cordee 4.x stays on the `v4.3.0` tag: 5.0 is not an upgrade path. 4.x lives on the `v4` branch.
