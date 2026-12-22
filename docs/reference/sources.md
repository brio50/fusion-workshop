---
title: Sources
parent: Reference
nav_order: 3
---

# Sources

Where the modeling rules come from, and how far to trust each source.

## Autodesk

| Rule | Source | Trust |
|---|---|---|
| Fully constrained sketches | [Fusion Help: fully constrain a sketch](https://help.autodesk.com/view/fusion360/ENU/?guid=SKT-FULLY-DEFINE-CONSTRAIN-SKETCH) | Official documentation |
| One component per part; components appear in a bill of materials | [Fusion Help: components](https://help.autodesk.com/view/fusion360/ENU/?guid=ASM-COMPONENTS) | Official documentation |
| One design holding all the parts | [Fusion API guide: Programming for Design Intent](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/DesignIntent_UM.htm) | Official documentation |
| Parameters linked to sketches; symmetry by constraints | [Autodesk certification: Design for Manufacturing objectives](https://damassets.autodesk.net/content/dam/autodesk/www/training-and-certification/docs/ACP_Design-for-Manufacturing_Exam-Objectives_121820.pdf) | Official skills list |
| Rules before sizes; derived sizes from a few top-level ones | J. Krenisky, "Sketching and Parametric Basics in Autodesk Fusion", Fusion Blog, 2026-05-19 | Autodesk staff guidance. No link: not verified |
| Name the steps; tie parts by relationships, not positions | S. McGarry, "Intent-Driven Design in Autodesk Fusion", Fusion Blog, 2026-09-07 | Autodesk staff guidance. No link: not verified |
| Never ignore rebuild warnings | [Autodesk University handout MFG121944](https://static.au-uw2-prd.autodesk.com/Class_Handout_MFG121944_Fusion_360_Sketching_Tips_to_Get_the_Most_Out_of_Your_Sketch_Jeff_Strater.pdf), J. Strater | Autodesk staff guidance |

## Tested in Fusion
Copies joined to the layout, patterns, rule-picked chamfers and fully constrained sketches were all tried in Fusion 2707.1.38 on 2026-12-19 and 2026-12-20, and held through size changes.

## Choices, not sources
- One design, no separate part files.
- Units from each model; rounding as one plugin setting for all projects.
- The parts list as a CSV file.
