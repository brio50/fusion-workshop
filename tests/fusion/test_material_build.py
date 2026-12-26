"""Materials (plugin/skills/core/SKILL.md, "Materials"): build one part per case, then run test_material_check.py.

Each part is a 1" cube. Six get a physical material from Fusion's Material Library; one keeps Fusion's default.
Two have an appearance set first: on one it is left, to see that the material doesn't replace it; on the other it is
cleared after the material with body.appearance = None, the way the core skill says.
"""

# (part name, library material or None for Fusion's default, appearance set before the material or None,
#  whether the appearance is cleared after the material)
CASES = [('Board walnut', 'Walnut', None, False),
         ('Board wood', 'Wood', None, False),
         ('Hardware: brass', 'Brass', None, False),
         ('Hardware: steel', 'Steel', None, False),
         ('Board leather left', 'Walnut', 'Leather - Weathered', False),
         ('Board leather cleared', 'Walnut', 'Leather - Weathered', True),
         ('Board default', None, None, False)]


def main():
    design = scratch(require_empty=True)
    a = app()
    materials = a.materialLibraries.itemByName('Fusion Material Library').materials
    appearances = a.materialLibraries.itemByName('Fusion Appearance Library').appearances
    root = design.rootComponent
    for k, (name, material, appearance, clear) in enumerate(CASES):
        occ = new_part(root, name, 1.0, (2.0 * k, 0, 0))
        body = occ.component.bRepBodies.item(0)
        if appearance:
            body.appearance = appearances.itemByName(appearance)
        if material:
            body.material = materials.itemByName(material)
        if clear:
            body.appearance = None
    put(design, 'material_cases', CASES)
    print('built | parts=%d | timeline=%d' % (len(CASES), design.timeline.count))
