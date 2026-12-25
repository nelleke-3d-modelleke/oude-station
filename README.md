# Oude station van Bergen op Zoom – FreeCAD-model (buitenkant)

<a href="https://nelleke-3d-modelleke.github.io/oude-station/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/oude-station/)**

![oude-station](renders/foto1900.png)


Houten station van de Staatsspoorwegen (1863), twee hoge eindgebouwen uit 1875, glazen uitbouw uit 1915, gesloopt in november 1970.

- `model/Oude_Station.FCStd` – mm; x langs de gevel (naar het zuiden), y naar het spoor, z = 0 perron.
- Twee voorzijden in één model: groep **B Voorzijde ca. 1900** (standaard zichtbaar) en **C Uitbouw 1915**. Wisselen: de ene groep verbergen en de andere tonen, of in de console na `inkleuren.py`: `fase('C')`.
- `scripts/`: `bouw.sh` (bouwt het model, ca. 25 s, FreeCAD moet draaien), `inkleuren.py` (FreeCAD-console), `renders.sh`, `render.sh --camera ... --fase B|C`, `download.py` (foto's), `haal_buurt.py` (buurpanden voor de renders).
- `scripts/fotocamera.json`: de teruggerekende camera's.

## Hoe gemeten
Er zijn geen bouwtekeningen gevonden. Vijf foto's (1870, ca. 1900, ca. 1920, ca. 1950, 1962) zijn samen in één ruimtelijk model vereffend: ruim 180 punten, mediane afwijking 0,4 pixel. De schaal komt uit het spoor in het plein (1435 mm) en de lengte van de mensen op de foto's; die is ca. 4% onzeker. De plaats van schoorstenen, vlaggenmast en kachelpijpen is bepaald als snijpunt van de zichtlijnen in de foto's van 1900 en ca. 1920. Totale lengte 51,2 m, waarvan het lage deel 29,4 m; nok eindgebouwen 9,6 m.

In 1915 bleef het oude dakvlak uit 1863 liggen; de uitbouw ervoor kreeg een vrijwel plat dak. De zijingang van het portaal, het windscherm met vier ruiten en het zonnescherm volgen de ansichtkaart (Het Utrechts Archief 162849). De klok in het fronton staat op 8.35 uur, zoals op de ansichtkaart.

## Aangenomen
- Op de ansichtkaart staat een vleugel van de zijdeur open; in het model is de deur dicht. De zuidkant van het portaal is gelijk gehouden aan de noordkant.
- Kleuren: alle foto's zijn zwart-wit. Gekozen: crème panelen, bruine stijlen, zinken dak.
- Perronzijde: opzet, stijlen, kap, borden en lantaarns volgen twee foto's, maar de precieze verdeling van deuren en ramen niet. Teksten "Arbeiderslokaal" en "Wachtkamer ... klasse" staan op de foto, de andere borden zijn aangevuld.
- Wand achter het zonnescherm (1915), kopgevel noord, regenpijpen, de plaats van de schoorsteen op het noordelijke eindgebouw.
- De gootlijst met kroontjes aan de spoorzijde is weggelaten.
- Plaats op de kaart +-10 m. Bomen, hagen en buurpanden (3DBAG, gebouwd tot en met 1920) staan alleen in de renders.
- Niet gemodelleerd: goederenloods, tolhuisjes/bijgebouwen, luifel aan de noordkant, interieur.

## Bronnen
Marius Broos, *Het station Bergen op Zoom* (mariusbroos.nl, via web.archive.org); stationsweb.nl; Het Utrechts Archief 162849 en 162850 (Wikimedia Commons); topotijdreis.nl. De foto's in `referentie/web/` zijn van derden en alleen voor eigen gebruik.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's PDOK (CC BY 4.0) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI).

De foto's in `referentie/` zijn niet opgenomen, omdat de rechten bij de makers liggen. Herkomst en licentie van de Commons-foto's staan in `referentie/commons.json`.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/oude-station/) bij, met de 3D-weergave. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling) (`scene`, daarna `render` of `renders`); FreeCAD en Blender zitten daarin. Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
