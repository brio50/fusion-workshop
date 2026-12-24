---
title: Model rules
parent: Reference
nav_order: 2
---

# Model rules

How the plugin builds and changes a design, so that it resizes without breaking. The rules follow Autodesk's own guidance; see [Sources](sources.md). The `core` skill carries out these rules, and Claude's check after every change verifies them (R-7 to R-9 and R-15 in [Requirements](requirements.md)).

## One design
A project is one Fusion design. Each part is a component inside it, so the parts all share the same parameters. There are no separate part files.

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
Each part has a physical material from Fusion's Material Library, which also gives it its colour. Wood parts get the wood named in the brief, such as Walnut, or plain Wood, which looks like oak, when none is named; hardware gets Steel or Brass. Fusion gives a new part Steel by default, which would make a wood part about 12.5 times too heavy. Reference shapes keep a colour only: they aren't made, so their weight doesn't matter (R-20 in [Requirements](requirements.md)).

## Build order
In Fusion's timeline, every step depends only on earlier ones:

```mermaid
flowchart TD
  params["Parameters"] --> layout["Layout"] --> parts["Parts"] --> copies["Copies"] --> hardware["Hardware"] --> reference["Reference shapes"]
```

## Sketches
Every sketch is fully constrained: its shape and position are completely fixed by rules and sizes, so nothing can drift.

```mermaid
flowchart TD
  anchor["Tie to the layout"] --> constrain["Add rules<br>level, square, centred"] --> size["Add sizes<br>from the parameters"] --> done{"Fully constrained?"}
  done -- no --> constrain
  done -- yes --> feature["Make the part"]
```

A board is sketched as its cross-section, thickness by width, then pulled out along its length. That direction is the grain, so the parts list gives each board's length along the grain.

## Repeated parts
A repeated part is one component used several times.

```mermaid
flowchart TD
  many{"More than one?"}
  many -- no --> one["One part"]
  many -- yes --> row{"Evenly spaced row?"}
  row -- yes --> pattern["Pattern"]
  row -- no --> joints["Copies joined<br>to the layout"]
```

Left and right parts that differ, such as a pair of sides with dados facing in, are two parts, each tied to the layout.

Nothing is placed at fixed coordinates; every part is tied to the layout, so it moves when the sizes change.
