"""Units and version (plugin/skills/core/SKILL.md, "Units"; plugin/skills/production/SKILL.md, the source row).

Sets the scratch design's units to each of mm, cm, ft and in, and checks that
fusionUnitsManager.distanceDisplayUnits reads each back, that defaultLengthUnits follows the design,
and that the preference for new designs is not changed. Restores the design's units at the end.
"""


def main():
    design = scratch()
    a = app()
    um = design.fusionUnitsManager
    DU = adsk.fusion.DistanceUnits
    pref = a.preferences.defaultUnitsPreferences.itemByName('Design')
    pref_before = pref.distanceDisplayUnits
    start = um.distanceDisplayUnits
    results = []
    spellings = {'mm': ('mm',), 'cm': ('cm',), 'ft': ('ft', 'foot', "'"), 'in': ('in', 'inch', '"')}
    for name, unit in [('mm', DU.MillimeterDistanceUnits), ('cm', DU.CentimeterDistanceUnits),
                       ('ft', DU.FootDistanceUnits), ('in', DU.InchDistanceUnits)]:
        um.distanceDisplayUnits = unit
        read = um.distanceDisplayUnits
        text = um.defaultLengthUnits
        results.append((read == unit, 'distanceDisplayUnits reads back ' + name + ' | read=' + str(read)))
        results.append((text in spellings[name], 'defaultLengthUnits follows the design for ' + name + ' | text=' + text))
        results.append((pref.distanceDisplayUnits == pref_before,
                        'new-design preference unchanged after setting ' + name + ' | pref=' + str(pref.distanceDisplayUnits)))
    um.distanceDisplayUnits = start
    version = a.version
    parts = version.split('.')
    results.append((len(parts) >= 3 and all(p.isdigit() for p in parts),
                    'Application.version is a dotted number | version=' + version))
    report(results)
