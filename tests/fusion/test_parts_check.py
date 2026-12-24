"""Parts list, step 2 of 2: parts_list() against hand-worked rows (R-16 to R-18).

Checks the rows in inches and in millimetres, with coarse, standard and fine rounding, the check rows for a
failing model (R-18) and the source row (R-17). It sets the design's units, so it isn't read-only.
"""

# (units, rounding): name -> (thickness, width, length), worked by hand from the sizes in test_parts_build
SIZES = {
    ('in', 'coarse'): {'Drawer side': ('1/2', '4', '12'), 'Rail': ('3/4', '3-1/2', '30'), 'Shelf': ('3/4', '10-1/8', '17-5/8')},
    ('in', 'standard'): {'Drawer side': ('1/2', '4', '12'), 'Rail': ('3/4', '3-1/2', '30'), 'Shelf': ('3/4', '10-1/16', '17-9/16')},
    ('in', 'fine'): {'Drawer side': ('1/2', '4', '12'), 'Rail': ('3/4', '3-1/2', '30'), 'Shelf': ('3/4', '10-1/32', '17-17/32')},
    ('mm', 'coarse'): {'Drawer side': ('14', '102', '306'), 'Rail': ('20', '90', '762'), 'Shelf': ('20', '256', '446')},
    ('mm', 'standard'): {'Drawer side': ('13', '102', '305'), 'Rail': ('20', '89', '762'), 'Shelf': ('19', '255', '446')},
    ('mm', 'fine'): {'Drawer side': ('13', '102', '305'), 'Rail': ('19.5', '89', '762'), 'Shelf': ('19', '255', '445.5')},
}
COUNTS = {'Drawer side': '2', 'Rail': '2', 'Shelf': '1'}


def expected(units, rounding, failures=()):
    size = SIZES[(units, rounding)]
    rows = [['kind', 'name', 'count', 'thickness', 'width', 'length', 'units']]
    rows += [['check', f, '', '', '', '', ''] for f in failures]
    rows += [['part', n, COUNTS[n]] + list(size[n]) + [units] for n in ('Drawer side',)]
    rows.append(['part', 'Knob', '1', '', '', '', ''])
    rows += [['part', n, COUNTS[n]] + list(size[n]) + [units] for n in ('Rail', 'Shelf')]
    rows.append(['hardware', '1/4-20 insert', '3', '', '', '', ''])
    rows.append(['source', app().version, '', '', '', '', ''])
    return rows


def compare(results, label, got, want):
    if got == want:
        results.append((True, label + ' | %d rows match' % len(want)))
        return
    for i in range(max(len(got), len(want))):
        g = got[i] if i < len(got) else None
        w = want[i] if i < len(want) else None
        if g != w:
            results.append((False, label + ' | row %d | got %s | expected %s' % (i, g, w)))
            return


def main():
    design = scratch()
    D = adsk.fusion.DistanceUnits
    results = []
    for units, setting in (('in', D.InchDistanceUnits), ('mm', D.MillimeterDistanceUnits)):
        design.fusionUnitsManager.distanceDisplayUnits = setting
        for rounding in ('coarse', 'standard', 'fine'):
            compare(results, '%s %s' % (units, rounding), parts_list(design, rounding), expected(units, rounding))
    design.fusionUnitsManager.distanceDisplayUnits = D.InchDistanceUnits
    failures = ['R-7: sketch "Shelf profile" is not fully constrained']
    compare(results, 'failing check (R-18)', parts_list(design, 'standard', failures=failures),
            expected('in', 'standard', failures))
    rows = parts_list(design, 'standard', model_version=3)
    results.append((rows[-1][:3] == ['source', app().version, '3'],
                    'source row (R-17) | %s' % rows[-1][:3]))
    text = csv_text(rows)
    results.append((text.startswith('kind,name,count,thickness,width,length,units\n') and '"' not in text.split('\n')[1],
                    'CSV text | header and plain rows | %d lines' % text.count('\n')))
    design.fusionUnitsManager.distanceDisplayUnits = D.CentimeterDistanceUnits
    try:
        parts_list(design, 'standard')
        results.append((False, 'centimetres | expected a refusal'))
    except ValueError:
        results.append((True, 'centimetres | refused: the skill asks the user'))
    design.fusionUnitsManager.distanceDisplayUnits = D.InchDistanceUnits
    report(results)
