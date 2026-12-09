job-feed-starter
A small Python job feed that cleans, normalizes, deduplicates, and searches the fictional job posts in data/jobs.json.
Requirements
- Python 3.10+
- No third-party packages are required to run the feed or API.
- pytest is needed only to run the test suite.
Run tests
From the repository root:
python -m pip install pytest
python -m pytest -q
Run the search API
From the repository root:
python -m jobfeed.api
The standard-library HTTP server listens on http://127.0.0.1:8000.
HTTP endpoint
GET /jobs
Optional query parameters:
Parameter	Description
city	Filters by city. Matching is case-insensitive, ignores extra whitespace, and recognizes the aliases implemented in jobfeed/feed.py.
q	Case-insensitive substring search in the job title.
fresher_only	Defaults to true. Set to false to include jobs at all experience levels. Accepted values are true, false, 1, 0, yes, and no (case-insensitive).


Example:
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst&fresher_only=false"
A successful response is JSON with this structure:
{
  "count": 0,
  "jobs": []
}
count is the number of matching jobs, and jobs contains the matching records. Results are deduplicated and sorted newest first using the posted_on field. City names in returned records are normalized.

Invalid fresher_only values return HTTP 400. Paths other than /jobs return HTTP 404. The API also returns HTTP 500 if the job data cannot be loaded or parsed.
Search from Python
from jobfeed.feed import load, search

results = search(
    load(),
    city="Pune",
    role_contains="analyst",
    fresher_only=True,
)
The search function accepts an iterable of job records and returns the filtered, deduplicated, city-normalized results sorted newest first.