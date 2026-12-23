"""Create the scratch design: a new, unsaved Fusion design, tagged so the other tests recognise it.

If the active document is already an empty tagged scratch design, it is reused. Leaves it active.
Closing it is the user's job.
"""


def main():
    a = app()
    doc = a.activeDocument
    fd = adsk.fusion.FusionDocument.cast(doc)
    if (fd is not None and not doc.isSaved and fd.design.attributes.itemByName(TAG_GROUP, TAG_NAME) is not None
            and is_empty(fd.design)):
        print('scratch | reused | doc=' + doc.name)
        return
    doc = a.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.FusionDocument.cast(doc).design
    design.attributes.add(TAG_GROUP, TAG_NAME, 'created by tests/fusion/open_scratch.py')
    print('scratch | created | doc=' + doc.name + ' | isSaved=' + str(doc.isSaved)
          + ' | active=' + str(a.activeDocument == doc) + ' | fusion=' + a.version)
