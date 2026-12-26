# OSINT Footprint Tool

Footprint audits for yourself, consenting collaborators, or contracted engagements.
**Use only with the subject's knowledge and consent.**

- Username enumeration with Sherlock
- Real-name search link for major social sites (opens in your browser; nothing is scraped)
- Reverse phone lookup (People Data Lookup on RapidAPI)
- Email breach check (Have I Been Pwned)

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python central_osint.py

Keys are read from environment variables. Never commit them.

| Variable | Used for |
|---|---|
| `RAPIDAPI_KEY`, `PEOPLE_DATA_KEY` | Reverse phone lookup |
| `HIBP_API_KEY` | Email breach check |

Reports are saved in `~/.osint-footprint/`. Delete them when the audit is finished.
