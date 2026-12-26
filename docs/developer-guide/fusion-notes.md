---
title: Fusion Notes
parent: Developer Guide
nav_order: 3
---

# Fusion Notes

How Fusion was seen to behave where Autodesk's documentation doesn't say, and the rule each observation led to. All were seen in Fusion 2707.1.38; another version may differ.

| Seen in Fusion | What the plugin does |
|---|---|
| A copy placed by moving it didn't hold its position. | Places copies with joints to the layout. |
| A part held by an as-built joint or a rigid group stayed put when the layout moved. | Counts such a part as not tied to the layout. |
| A part jointed to the layout, or in a pattern that is, followed when the layout moved. | Uses joints and patterns for every copy. |
| A rectangular pattern repeats its first count in the second direction unless told otherwise. | Always sets the second count to 1. |
| A new part's material is Steel, about 12.5 times too heavy for wood. | Gives every part a material. |
| A position read in the same script as a change can be out of date. | Reads positions in a separate call. |
| A script that fails is undone. | Fixes the script and runs it again, with nothing to clean up. |

The [core skill](https://github.com/brio50/fusion-workshop/blob/main/skills/core/SKILL.md) has every observation, with its date. The tests in [tests/fusion](https://github.com/brio50/fusion-workshop/tree/main/tests/fusion) repeat the main ones; [CONTRIBUTING.md](https://github.com/brio50/fusion-workshop/blob/main/CONTRIBUTING.md#test-the-skills-in-fusion) says how to run them.
