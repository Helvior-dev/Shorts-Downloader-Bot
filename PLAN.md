# Plan

| Order | Task | Depends on | Verification |
|---|---|---|---|
| 1 | Record supported links, delivery and cleanup limits. | — | Compare README with bot, handler and downloader. |
| 2 | Check link parsing, redaction and request isolation after changes. | — | Run `python -m unittest discover -s tests -v` with mocks. |
| 3 | Optionally check real platform delivery on one bot instance. | 2, permission | Send one permitted link; verify cleanup, album shape and absence of polling conflicts. |

Independent: 1 and 2. Deployment is outside the documentation task.
