---
title: Model Rules
parent: Developer Guide
nav_order: 2
redirect_from: /reference/model-rules.html
---

# Model Rules

How the plugin builds and changes a design, so that it resizes without breaking. The rules follow Autodesk's own guidance, cited where it applies and listed in [References](../references.md). The `core` skill carries out these rules, and Claude's check after every change verifies them (R-7 to R-9 and R-15 in [Requirements](requirements.md)).

## One Design
A project is one Fusion design. Each part is a component inside it {% include cite.html key="ADSK-Intent" %}, so the parts all share the same parameters. There are no separate part files. Fusion lists components in a bill of materials {% include cite.html key="ADSK-Components" %}.

```mermaid
flowchart TD
  design["The design"] --> params["Parameters"]
  design --> layout["Layout sketch"]
  design --> parts["Parts"]
  design --> hardware["Hardware"]
  design --> reference["Reference shapes"]
  params -. set .-> layout
  layout -. places .-> parts
```

Reference shapes are things the piece is built around but that aren't part of it, such as the sofa a base sits under. They are components named "Reference: ...", see-through and tied to the layout like a part, so they move when the sizes change. The parts list and the size limits leave them out.

## Materials
Each part has a physical material from Fusion's Material Library, which gives it its weight and, for most woods, its colour. Wood parts get the wood named in the brief, such as Walnut, or plain Wood, which looks like oak, when none is named. Fusion shows some woods, such as Maple, Birch and Ash, as plain grey; those get the look of the nearest wood, such as light bamboo, and keep their own weight. Hardware gets Steel or Brass. Fusion gives a new part Steel by default, which would make a wood part about 12.5 times too heavy. Reference shapes keep a colour only: they aren't made, so their weight doesn't matter (R-20 in [Requirements](requirements.md)).

## Build Order
In Fusion's timeline, every step is named for what it does {% include cite.html key="McGarry26" %} and depends only on earlier ones:

```mermaid
flowchart TD
  params["Parameters"] --> layout["Layout"] --> parts["Parts"] --> copies["Copies"] --> hardware["Hardware"] --> reference["Reference shapes"]
```

## Sketches
Every sketch is fully constrained: its shape and position are completely fixed by rules and sizes, so nothing can drift {% include cite.html key="ADSK-Sketch" %}. The rules come before the sizes, and most sizes derive from a few main ones {% include cite.html key="Krenisky26" %}; centring is done with rules, and sizes are linked to parameters {% include cite.html key="ADSK-Exam20" %}. A rebuild warning is never ignored {% include cite.html key="Strater17" %}.

```mermaid
flowchart TD
  anchor["Tie to the layout"] --> constrain["Add rules<br>level, square, centred"] --> size["Add sizes<br>from the parameters"] --> done{"Fully constrained?"}
  done -- no --> constrain
  done -- yes --> feature["Make the part"]
```

A board is sketched as its cross-section, thickness by width, then pulled out along its length. That direction is the grain, so the parts list gives each board's length along the grain.

## Parameters
Every main size does something: changing it changes the model, and changing it back restores it. A parameter can look as if it sets a size that is really typed into a sketch, so Claude's check tries each one, as Anthropic's own Fusion plugin does {% include cite.html key="Anthropic26" %}, and leaves the model as it was. A size limit is the exception: it can be there only to be checked against.

## Repeated Parts
A repeated part is one component used several times.

```mermaid
flowchart TD
  many{"More than one?"}
  many -- no --> one["One part"]
  many -- yes --> row{"Evenly spaced row?"}
  row -- yes --> pattern["Pattern"]
  row -- no --> joints["Copies joined<br>to the layout"]
```

A row is measured from its end, never its centre: from the centre, the distance is zero when the count is one, and Fusion can't solve it.

Left and right parts that differ, such as a pair of sides with dados facing in, are two parts, each tied to the layout.

Nothing is placed at fixed coordinates; every part is tied to the layout, so it moves when the sizes change {% include cite.html key="McGarry26" %}.

## Choices Without a Source
These are the project's own decisions, not Autodesk guidance:
- One design, with no separate part files.
- Units from each model, and rounding as one plugin setting for all projects.
- The parts list as a CSV file.
