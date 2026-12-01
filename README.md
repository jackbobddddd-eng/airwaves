# airwaves

> Public cameras that permit viewing, internet radio that plays, and a walkie-talkie
> over your LAN. One terminal command.

A single Python file, no dependencies, no API keys. It does three things, each of
them with sources that actually allow it.

## 1. Public cameras

Only sources that publish their feeds for public viewing. No scanning, no
default-password guessing, no feeds that were not meant to be seen.

| Source | What it is | Key needed |
|---|---|---|
| Caltrans | 3,600+ California highway cameras, open data, refreshed every minute | none |
| Windy Webcams | Publicly shared weather and scenery cams | free key, optional |

If a source needs a key, `airwaves` says so and carries on with the others.
Every camera listed carries its own licence or terms link, so you can check
before you look.

## 2. Radio

The [Radio Browser](https://www.radio-browser.info/) directory: 229 countries,
tens of thousands of stations, public domain data, no key. `airwaves` searches
it and plays a stream through `afplay`.

## 3. Walkie-talkie

Text chat over your own LAN with no server: one Mac runs `airwaves radio-talkie
--host`, another joins with `--join <ip>`. UDP broadcast, plain text, works while
both are on the same Wi-Fi. This is a LAN tool, not a radio transmitter — it does
not touch any licensed frequency.

## Install

Nothing to install. Python 3 is on macOS already.

```sh
git clone https://github.com/jackbobddddd-eng/airwaves.git
cd airwaves
./airwaves --help
```

## Use

```sh
./airwaves                          # the menu
./airwaves cams --limit 5           # public cameras, live stills and streams
./airwaves cams --district 4        # one Caltrans district
./airwaves radio --station jazz     # search and play a station
./airwaves radio --country Iceland  # by country
./airwaves talkie --host            # start a walkie-talkie channel
./airwaves talkie --join 10.0.0.5   # join one on your LAN
```

Live streams are `.m3u8` (HLS). macOS does not play those with `afplay`; use
`ffplay` or VLC on the URL the tool prints. The still images open in Preview:

```sh
curl -o cam.jpg "<the still URL airwaves printed>"
open cam.jpg
```

## What this does not do

- No scanning for cameras. It reads directories that publish their feeds.
- No default-credential attempts on anyone's device.
- No transmission on amateur, marine, aviation or any licensed band.
- No recording of anyone.

## Test

```sh
python3 tests/test-airwaves.py
```

13 checks: argument handling, that every camera source declares its terms, that
the multicast group is administratively scoped and TTL 1, that two copies can
run on one Mac, that a message round-trips, and that the source contains no
port scanning, no credential guessing and no radio hardware. The two live-source
checks skip when there is no connection.

## Licence

MIT.
