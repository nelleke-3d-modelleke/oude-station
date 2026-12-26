"""In de FreeCAD-Python-console: exec(open(__import__('os').path.expanduser('~/Programming/oude-station/scripts/inkleuren.py')).read())
Opent model/<NAAM>.FCStd, geeft elk object zijn kleur (eigenschap Kleur -> kleuren.json) en slaat op."""
import FreeCAD as App, FreeCADGui as Gui, json, time
_t=time.time(); _N='Oude_Station'; _D=_N; _R=__import__('os').path.expanduser('~/Programming/oude-station')
# een nog geopende oudere versie zou het net gebouwde bestand overschrijven: eerst sluiten en van schijf lezen
if _D in App.listDocuments():
    if Gui.getDocument(_D).Modified and not globals().get('WEGGOOIEN'): raise RuntimeError('%s heeft niet-opgeslagen wijzigingen: sla op of sluit het zelf'%_D)
    App.closeDocument(_D)
_d=App.openDocument(_R+'/model/%s.FCStd'%_N); print('open %.0fs'%(time.time()-_t))
_d.UndoMode=0; _K=json.load(open(_R+'/scripts/kleuren.json'))
for _o in _d.Objects:
    if not _o.isDerivedFrom('App::Link') and hasattr(_o,'Kleur'):
        _o.ViewObject.ShapeColor=tuple(_K[_o.Kleur]); _o.ViewObject.Visibility=not _o.Name.startswith('Def_')
        if _o.isDerivedFrom('Part::Feature'): _o.ViewObject.DisplayMode='Shaded'
for _o in _d.Objects:
    if _o.isDerivedFrom('App::Link'): _o.ViewObject.Visibility=True
    elif _o.Name.startswith('Groep_') and not _o.Name.startswith(('Groep_0','Groep_CUitbouw')): _o.ViewObject.Visibility=True
    elif _o.Name.startswith(('Groep_0','Groep_CUitbouw')): _o.ViewObject.Visibility=False      # bibliotheek; uitbouw 1915 staat standaard uit
print('kleur %.0fs'%(time.time()-_t))
_v=Gui.getDocument(_d.Name).ActiveView; _v.setCameraType('Perspective'); _v.viewIsometric(); _v.fitAll(); print('beeld %.0fs'%(time.time()-_t))
_d.save(); Gui.getDocument(_d.Name).Modified=False; print('opgeslagen %.0fs'%(time.time()-_t))
def fase(f):
    """fase('B') = voorzijde ca. 1900, fase('C') = uitbouw 1915"""
    def alle(g):
        for o in g.Group:
            if o.isDerivedFrom('App::DocumentObjectGroup'): yield from alle(o)
            else: yield o
    for n,k in(('Groep_BVoorzijdeCa1900','B'),('Groep_CUitbouw1915','C')):
        g=_d.getObject(n); g.ViewObject.Visibility=k==f
        for o in alle(g): o.ViewObject.Visibility=k==f
fase('B'); _d.save(); Gui.getDocument(_d.Name).Modified=False
