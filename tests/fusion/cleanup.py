"""Empty the scratch design: delete its whole timeline and the tests' stored data. Keeps the tag."""


def main():
    design = scratch()
    tl = design.timeline
    if tl.count:
        tl.moveToBeginning()
        tl.deleteAllAfterMarker()
    for p in list(design.userParameters):
        p.deleteMe()
    drop_data(design)
    print('cleanup | empty=' + str(is_empty(design)) + ' | timeline=' + str(tl.count))
    if not is_empty(design):
        raise Exception('the scratch design is not empty after cleanup')
