# The NASA map

The film can fly over a true satellite map of the Earth, with borders, coloured countries, pins and routes. It is one of the strongest openings, if it moves at once and turns into a scene within about 15 seconds.

## A map shot

```json
{"at": "0.0", "bg": "map",
 "view": [[20, 30, 200], [2.35, 48.85, 12]],
 "countries": [{"name": "France", "color": "#ffd23f", "at": "0.0+1"}],
 "routes": [{"points": [[-74, 40.7], [-30, 50], [2.35, 48.85]], "at": "0.1", "seconds": 2.5}],
 "pins": [{"lon": 2.35, "lat": 48.85, "text": "PARIS", "at": "0.1"}]}
```

- `view` is the camera path. Each point is `[longitude, latitude, width]`, and width means how many degrees of longitude fit in the frame: 360 is the whole Earth, 60 a continent, 12 a country, 3 a region.
- Use two points for one move, more for a longer flight. The points share the time of the shot equally.
- West and south are negative numbers.
- `countries` uses today's English names, as in the Natural Earth data ("United States of America", "Dem. Rep. Congo"). A wrong name stops the render with a message.
- `borders: false` hides modern borders. Do this for old history, because today's borders would be wrong.

## Sharp close-ups

The included world picture (5400 x 2700) is sharp down to a width of about 60 degrees, and soft below 25. For closer views:

1. Download the large picture once (27 MB; ask first). NASA Earth Observatory, Blue Marble Next Generation, July:
   `https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/july/world.topo.bathy.200407.3x21600x10800.jpg`
2. Cut out the area you need, with some space around it (west, east, south, north):

```bash
python3 SKILL/scripts/map_region.py world.topo.bathy.200407.3x21600x10800.jpg france -8 12 40 53
```

The map uses this piece by itself when the camera comes close. It is sharp down to about 15 degrees. For a single city, move to a drawn scene instead.

## Be careful

- Modern borders come from Natural Earth, which shows who controls an area in fact. Some countries, for example India, have laws about how their borders are drawn. Check the rules where the audience lives, and leave borders off if you are unsure.
- Old empires had no exact borders. Show them as a soft area and say "about".
- Credit in the description: "Map: NASA Earth Observatory, Blue Marble Next Generation."
