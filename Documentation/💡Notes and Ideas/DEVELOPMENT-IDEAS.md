# Development ideas — CAPTURE.crawler

← [Wiki home](../README.md)

These are directions that the code and history show, with their reasons. Roadmap items live only in the APK.audio root `roadmap.htm`.

## A folder as one text
The dump puts a whole project in one file with a map at the top. A person or a tool can read it from start to end.

## Same pipeline, two doors
The desktop program and the bus worker use the same crawl modules. The worker stages the upload, runs them and removes the staging folder.

## One owner for web copying
The Web Crawler tab is now a front end to CAPTURE.WebScraper, so robots and rate rules are in one place.
