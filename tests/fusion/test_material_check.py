"""Materials, read-only: after test_material_build.py.

For each part: its physical material; its appearance and where Fusion says it comes from; and its density worked out
from Fusion's own mass and volume, against the library material's. An appearance set before the material and left
stays on top of it; cleared, the material's own shows; one set after the material shows, and the weight stays the
material's. The part left alone shows Fusion's default.
"""

# Fusion's default physical material for a new body, which weighs wood as steel. Seen in Fusion 2707.1.38.
DEFAULT = 'Steel'
# Fusion's API docs say a body's appearance, once set, reports OverrideAppearanceSource; Fusion 2707.1.38
# reported BodyAppearanceSource. Either way it isn't the material's.


def main():
    design = scratch()
    a = app()
    materials = a.materialLibraries.itemByName('Fusion Material Library').materials
    S = adsk.core.AppearanceSourceTypes
    by_name = {o.component.name: o for o in design.rootComponent.occurrences}
    results = []
    for name, material, appearance, clear, after in get(design, 'material_cases'):
        body = by_name[name].component.bRepBodies.item(0)
        want = material or DEFAULT
        lib = materials.itemByName(want)
        left = after or (None if clear else appearance)
        want_appearance = left or lib.appearance.name
        want_source = S.BodyAppearanceSource if left else S.MaterialAppearanceSource
        pp = body.physicalProperties
        density = pp.mass / pp.volume * 1e6          # kg per cm^3, to kg per m^3
        densities = [p.value for p in lib.materialProperties if p.name == 'Density']
        got_material = body.material.name if body.material else None
        got_appearance = body.appearance.name if body.appearance else None
        results.append((got_material == want, '%s | material | %s' % (name, got_material)))
        results.append((got_appearance == want_appearance and body.appearanceSourceType == want_source,
                        '%s | appearance | %s | source=%d (material=%d, body=%d)'
                        % (name, got_appearance, body.appearanceSourceType,
                           S.MaterialAppearanceSource, S.BodyAppearanceSource)))
        results.append((any(abs(density - d) <= 0.01 * d for d in densities),
                        '%s | density from mass and volume | %.0f kg/m3 (library: %s)'
                        % (name, density, ', '.join('%g' % d for d in densities))))
    report(results)
