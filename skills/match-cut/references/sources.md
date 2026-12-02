# Sources for match cuts

Open libraries only. The licence that counts is the one on the item's own page: read it for each file, record the page
URL, and drop anything restricted. Curl needs a descriptive User-Agent for Wikimedia. Fetch into a new empty folder.

| library | search | licence on the item page |
|---|---|---|
| Wikimedia Commons | `https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=<terms>+filetype:bitmap&gsrnamespace=6&prop=imageinfo&iiprop=url\|extmetadata&iiurlwidth=1600&format=json` | "Licensing" box; API: `extmetadata.LicenseShortName`. Accept Public domain, CC0; CC BY and CC BY-SA need attribution (and share-alike), so check with the user. |
| NASA Image and Video Library | `https://images-api.nasa.gov/search?q=<terms>&media_type=image`, files via `https://images-api.nasa.gov/asset/<nasa_id>` (use https, follow redirects) | NASA media is generally not copyrighted; the item's metadata names the credit line. Some images carry third-party credits: read them. |
| The Met | `https://collectionapi.metmuseum.org/public/collection/v1/search?hasImages=true&isPublicDomain=true&q=<terms>`, then `/objects/<id>` | `isPublicDomain` and `primaryImage` on the object; Open Access means CC0. |
| Smithsonian Open Access | `https://api.si.edu/openaccess/api/v1.0/search?q=<terms>+AND+online_media_type:Images&api_key=<key>` (free key from api.data.gov) | `content.descriptiveNonRepeating.metadata_usage.access` must be `CC0`. |
| Library of Congress | `https://www.loc.gov/pictures/search/?q=<terms>&fo=json` | "Rights Advisory" on the item page; many items are "no known restrictions", read it. |
| Internet Archive | `https://archive.org/advancedsearch.php?q=<terms>+AND+mediatype:image&fl[]=identifier&rows=20&output=json` | `licenseurl` and "Rights" on `/details/<id>`; accept public-domain marks and CC0 only. |
| Europeana | `https://api.europeana.eu/record/v2/search.json?wskey=<key>&query=<terms>&reusability=open&media=true` (free key) | `rights` field must be a public-domain mark or CC0. |
| Rijksmuseum | `https://www.rijksmuseum.nl/en/search?q=<terms>&imgonly=True` and its open data API (free key) | Collection images are CC0 / public domain; confirm on the object page. |
| New York Public Library | `https://digitalcollections.nypl.org/search/index?keywords=<terms>&filters[rights]=pd` | "Public Domain" shown on the item page; use the "Public domain" filter. |
| National Gallery of Art | `https://www.nga.gov/open-access-images.html` and the `opendata` CSV on GitHub | "Open Access" tag on the object page; images are CC0. |

Searches that find circles: moon, sun, planet, coin obverse, wall clock, plate, wheel, button, porthole, compass, bowl from above.
Prefer straight-on, evenly lit views; tilted circles become ellipses, which `detect` does not model.
