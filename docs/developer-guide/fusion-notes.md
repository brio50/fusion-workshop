---
title: Fusion Notes
parent: Developer Guide
nav_order: 3
---

# Fusion Notes

How Fusion was seen to behave where Autodesk's documentation doesn't say, and the rule each observation led to.

## Seen in This Plugin's Tests
All were seen in Fusion 2707.1.38; another version may differ.

| Seen in Fusion | What the plugin does |
|---|---|
| A copy placed by moving it didn't hold its position. | Places copies with joints to the layout. |
| A part held by an as-built joint or a rigid group stayed put when the layout moved. | Counts such a part as not tied to the layout. |
| A part jointed to the layout, or in a pattern that is, followed when the layout moved. | Uses joints and patterns for every copy. |
| A rectangular pattern repeats its first count in the second direction unless told otherwise. | Always sets the second count to 1. |
| A new part's material is Steel, about 12.5 times too heavy for wood. | Gives every part a material. |
| Maple, Birch, Ash and a few other wood materials look plain grey. | Keeps the material and sets the nearest wood's look on top. |
| Clearing a part's appearance when none was set on it shows the warning "This appearance cannot be deleted". | Clears an appearance only when one was set on the part. |
| A position read in the same script as a change can be out of date. | Reads positions in a separate call. |
| A script that fails is undone. | Fixes the script and runs it again, with nothing to clean up. The check also uses this: it tries every parameter, then fails on purpose. |
| After such an undo, the document still counts as modified, though nothing in it changed. | Tells the designer there is nothing to save. |
| A sketch distance that became zero failed. Set back, it solved the other way round: a row of two stretchers came back with one outside the frame, and Fusion reported no error. | Measures a row from its end, never its centre, and tries every count one lower. |
| A script that calls its own `run` function runs twice. | Defines `run` and never calls it. |

## Seen by Anthropic
Anthropic's Claude for Manufacturing plugin uses the same Fusion MCP Server and lists what it saw {% include cite.html key="Anthropic26" %}. These two haven't been seen in this plugin's own tests:

| Seen by Anthropic | What the plugin does |
|---|---|
| Fusion can keep an earlier script and run it again with every later one, adding shapes nobody asked for, until Fusion restarts. | Lists the bodies and sketches before and after each change, and stops if any are unexpected (R-21 in [Requirements](requirements.md)). |
| A call that takes 60 seconds is lost. | Splits long work into calls of under about 25 seconds. |

The [core skill](https://github.com/brio50/fusion-workshop/blob/main/plugin/skills/core/SKILL.md) has every observation, with its date. The tests in [tests/fusion](https://github.com/brio50/fusion-workshop/tree/main/tests/fusion) repeat the main ones; [CONTRIBUTING.md](https://github.com/brio50/fusion-workshop/blob/main/CONTRIBUTING.md#test-the-skills-in-fusion) says how to run them.
