# Email in the Omnichannel Inbox

**YouTube:** see `video.json` · **Length:** 2:50 · **Source:** [CrestApps.OrchardCore#817](https://github.com/CrestApps/CrestApps.OrchardCore/pull/817)

A demo of email as a channel of the omnichannel inbox: the support mailbox under Omnichannel Addresses, its sending
limits, warm-up and sending health, and a customer conversation answered from the messaging workspace. The title,
description and tags YouTube shows are in `video.json`.

This video was recorded outside this repository's pipeline (it has no storyboard or recorder scenes), so it can't be
rebuilt from this folder. The MP4 is attached to its GitHub release, never committed. It is the first video published
through the **Publish video** workflow, and is uploaded **private**.

## Recording it again

It was recorded on a test site of the pull request's branch with fake data only (`@example.test` addresses). To
remake it in the house style, write a `storyboard.json` and `recorder/Scenes.cs` with the
[qcs-video-producer skill](../../.agents/skills/qcs-video-producer/SKILL.md), and publish it as `v2`.
