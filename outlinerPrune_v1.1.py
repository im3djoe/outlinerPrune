## ScriptName : outlinerPrune
## Contents   : Prune selected or coloured items in outliner with single click.
## Author     : Joe Wu
## URL        : https://www.youtube.com/@Im3dJoe
## Since      : 2025/10
## Version    : 1.1  Fixed duplicate name issue + safer attribute handling

## Other Note : Tested in Maya 2023 Windows environment
## Install    : Copy and paste script into a Python tab in Maya Script Editor

import maya.cmds as mc

def safeSetHidden(node, state):
    """Safely sets hiddenInOutliner on valid transform nodes."""
    if mc.objExists(node) and mc.attributeQuery("hiddenInOutliner", node=node, exists=True):
        try:
            mc.setAttr(node + ".hiddenInOutliner", state)
        except:
            pass

def outlinerPrune():
    if mc.window('pruneOutliner', exists=True):
        mc.deleteUI('pruneOutliner')
    pruneOutlinerUI = mc.window('pruneOutliner', title=' ', w=120, mxb=0, mnb=0)
    mc.frameLayout(labelVisible=False)
    mc.text(label='', h=3)
    mc.rowColumnLayout(nc=5, cw=[(1, 30), (2, 1), (3, 30), (4, 10), (5, 30)])
    mc.iconTextButton(image='nodeGrapherModeSimpleLarge.png',  c='pruneOutlinerOn()')
    mc.text(label='')
    mc.iconTextButton(image='nodeGrapherModeSimpleLarge.png', bgc=[.5, 0.27, 0.27], c='pruneOutlinerColour()')
    mc.iconTextButton(image="branch-vline.svg",  en=0)
    mc.iconTextButton(image='nodeGrapherModeAllLarge.png',  c='pruneOutlinerOff()')
    mc.text(label='', h=3)
    mc.showWindow(pruneOutlinerUI)
    mc.window('pruneOutliner', e=1, w=90)

def pruneOutlinerColour():
    listAll = mc.ls(fl=True, l=True, type='transform')
    dataX = []
    for A in listAll:
        if mc.attributeQuery("outlinerColor", node=A, exists=True):
            v = mc.getAttr(A + '.outlinerColor')
            if v and sum(v[0]) != 0.0:
                dataX.append(A)
    if dataX:
        mc.select(dataX)
        pruneOutlinerOn()
    refreshOutliner()
    
def pruneOutlinerOn():
    selList = mc.ls(sl=True, fl=True, l=True)
    if not selList:
        return

    new_dataCollect = []
    for s in selList:
        # ensure full path is used
        parts = s.split('|')[1:]
        full_paths = ['|' + '|'.join(parts[:i]) for i in range(1, len(parts) + 1)]
        new_dataCollect += full_paths

    # Hide all siblings of selected paths
    for item in new_dataCollect:
        children = mc.listRelatives(item, children=True, fullPath=True, typ='transform') or []
        for c in children:
            safeSetHidden(c, 1)

    # Hide all top-level transforms first
    allNodes = mc.ls(dag=True, fl=True, l=True, type='transform')
    topList = set()
    for node in allNodes:
        splitNode = node.split('|')
        if len(splitNode) > 1:
            top = '|' + splitNode[1]
            topList.add(top)
    for t in topList:
        safeSetHidden(t, 1)

    # Unhide all selected hierarchy paths
    for s in selList:
        parts = s.split('|')[1:]
        full_paths = ['|' + '|'.join(parts[:i]) for i in range(1, len(parts) + 1)]
        for item in full_paths:
            safeSetHidden(item, 0)

    # Show only selected
    mc.select(selList)
    refreshOutliner()

def pruneOutlinerOff():
    # Unhide all transforms
    listAll = mc.ls(fl=True, l=True, type='transform')
    for a in listAll:
        safeSetHidden(a, 0)
    refreshOutliner()

def refreshOutliner():
    outliner_panels = mc.getPanel(type='outlinerPanel') or []
    for panel in outliner_panels:
        try:
            if mc.outlinerEditor(panel, q=True, exists=True):
                mc.outlinerEditor(panel, e=True, showSelected=False, refresh=True)
        except:
            pass


outlinerPrune()
# Utility
