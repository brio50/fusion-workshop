"""Materials (plugin/skills/core/SKILL.md, "Materials"): build one part per case, then run test_material_check.py.

Each part is a 1" cube. All but one get a physical material from Fusion's Material Library; that one keeps Fusion's
default. Two have an appearance set first: on one it is left, to see that the material doesn't replace it; on the
other it is cleared after the material, the way the core skill says. Maple, whose own look is a plain grey, is built
as it comes and with a wood's appearance set on top.
"""

# (part name, library material or None for Fusion's default, appearance set before the material or None,
#  whether the appearance is cleared after the material, appearance set after the material or None)
CASES = [('Board walnut', 'Walnut', None, False, None),
         ('Board wood', 'Wood', None, False, None),
         ('Hardware: brass', 'Brass', None, False, None),
         ('Hardware: steel', 'Steel', None, False, None),
         ('Board leather left', 'Walnut', 'Leather - Weathered', False, None),
         ('Board leather cleared', 'Walnut', 'Leather - Weathered', True, None),
         ('Board maple', 'Maple', None, False, None),
         ('Board maple as bamboo', 'Maple', None, False, 'Bamboo Light - Semigloss'),
         ('Board default', None, None, False, None)]


def main():
    design = scratch(require_empty=True)
    a = app()
    materials = a.materialLibraries.itemByName('Fusion Material Library').materials
    appearances = a.materialLibraries.itemByName('Fusion Appearance Library').appearances
    root = design.rootComponent
    for k, (name, material, appearance, clear, after) in enumerate(CASES):
        occ = new_part(root, name, 1.0, (2.0 * k, 0, 0))
        body = occ.component.bRepBodies.item(0)
        if appearance:
            body.appearance = appearances.itemByName(appearance)
        if material:
            body.material = materials.itemByName(material)
        if clear and body.appearanceSourceType != adsk.core.AppearanceSourceTypes.MaterialAppearanceSource:
            body.appearance = None
        if after:
            body.appearance = appearances.itemByName(after)
    put(design, 'material_cases', CASES)
    print('built | parts=%d | timeline=%d' % (len(CASES), design.timeline.count))
