<!-- numbers -->
Fastest in 45 of 46 tests, tied in 1, behind in 0. Least memory in 38 of 46 tests, tied in 5, behind in 3.

Behind in time: nowhere.

Behind in memory: api, 1000 merge requests, 1.6x behind xh; api, 700 merge requests (second set), 1.3x behind xh; api, 700 merge requests, --jq (second set), 1.1x behind xh.

## What a call asks GitLab for

| | blab | glab | curl | xh |
|---|---|---|---|---|
| api, one project | 1 REST | 1 REST | 1 REST | 1 REST |
| api, one project, --jq | 1 REST | 1 REST | 1 REST | 1 REST |
| api, 30 merge requests | 1 REST | 1 REST | 1 REST | 1 REST |
| api, 30 merge requests, --jq | 1 REST | 1 REST | 1 REST | 1 REST |
| api, 100 merge requests | 1 REST | 1 REST | 1 REST | 1 REST |
| api, 100 merge requests, --jq | 1 REST | 1 REST | 1 REST | 1 REST |
| api, 1000 merge requests | 1 REST | 1 REST | 1 REST | 1 REST |
| api, 1000 merge requests, --jq | 1 REST | 1 REST | 1 REST | 1 REST |
| api --paginate, 10 pages, --jq | 10 REST | 10 REST |  |  |
| api graphql | 1 GraphQL | 1 GraphQL | 1 GraphQL |  |
| mr view, title and state | 1 REST | 1 REST |  |  |
| mr view, 250 comments | 14 REST | 14 REST |  |  |
| mr list | 1 REST | 1 REST |  |  |
| mr list, 30 items | 1 REST | 1 REST |  |  |
| mr list, 100 items, --jq | 1 REST | 1 REST |  |  |
| mr diff, 300 KB | 3 REST | 3 REST |  |  |
| issue view, with 30 comments | 2 REST | 3 REST |  |  |
| issue list, 30 issues | 1 REST | 1 REST |  |  |
| ci list | 1 REST | 1 REST |  |  |
| release list | 1 REST | 1 REST |  |  |
| release view | 1 REST | 1 REST |  |  |
| repo view | 2 REST | 2 REST |  |  |

## Every row

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one project | blab | 5.6 | 1.6 | 7.1 |
|  | curl | 15.0 | 13.5 | 13.4 |
|  | xh | 25.4 | 24.2 | 8.4 |
|  | glab | 60.8 | 48.7 | 57.2 |
| api, one project, --jq | blab | 5.6 | 1.5 | 7.4 |
|  | curl | 15.2 | 15.2 | 13.4 |
|  | xh | 26.2 | 26.2 | 8.4 |
|  | glab | 62.4 | 50.0 | 57.4 |
| api, 30 merge requests | blab | 9.1 | 1.4 | 7.5 |
|  | curl | 19.1 | 14.2 | 13.4 |
|  | xh | 29.2 | 25.1 | 8.5 |
|  | glab | 64.5 | 48.7 | 57.1 |
| api, 30 merge requests, --jq | blab | 8.9 | 1.6 | 7.8 |
|  | curl | 19.9 | 17.0 | 13.4 |
|  | xh | 30.0 | 26.9 | 8.5 |
|  | glab | 65.4 | 49.6 | 57.8 |
| api, 100 merge requests | blab | 15.9 | 1.6 | 8.4 |
|  | curl | 25.4 | 14.5 | 13.4 |
|  | xh | 36.3 | 25.6 | 8.6 |
|  | glab | 72.5 | 49.9 | 57.3 |
| api, 100 merge requests, --jq | blab | 16.7 | 1.7 | 8.8 |
|  | curl | 28.4 | 18.6 | 13.4 |
|  | xh | 39.0 | 29.9 | 8.6 |
|  | glab | 75.4 | 54.0 | 58.6 |
| api, 1000 merge requests | blab | 108 | 3.1 | 17.2 |
|  | curl | 115 | 15.9 | 13.4 |
|  | xh | 127 | 29.7 | 11.0 |
|  | glab | 163 | 51.9 | 57.6 |
| api, 1000 merge requests, --jq | blab | 105 | 3.8 | 17.5 |
|  | curl | 132 | 52.0 | 16.4 |
|  | xh | 151 | 61.8 | 16.5 |
|  | glab | 184 | 87.1 | 69.5 |
| api --paginate, 10 pages, --jq | blab | 47.0 | 6.0 | 8.0 |
|  | glab | 104 | 65.5 | 61.2 |
| api graphql | blab | 5.7 | 1.5 | 7.2 |
|  | curl | 15.6 | 14.2 | 13.4 |
|  | glab | 60.2 | 49.2 | 57.0 |
| mr view, title and state | blab | 2.6 | 1.1 | 7.2 |
|  | glab | 49.0 | 46.5 | 58.4 |
| mr view, 250 comments | blab | 76.7 | 6.7 | 8.5 |
|  | glab | 114 | 53.7 | 58.9 |
| mr list | blab | 5.8 | 1.2 | 7.8 |
|  | glab | 54.0 | 48.4 | 58.3 |
| mr list, 30 items | blab | 5.5 | 1.1 | 7.6 |
|  | glab | 54.2 | 48.4 | 60.4 |
| mr list, 100 items, --jq | blab | 12.8 | 1.5 | 9.1 |
|  | glab | 67.7 | 57.5 | 61.6 |
| mr diff, 300 KB | blab | 19.8 | 2.0 | 8.9 |
|  | glab | 67.1 | 49.5 | 59.8 |
| issue view, with 30 comments | blab | 4.4 | 1.6 | 7.2 |
|  | glab | 52.0 | 47.2 | 58.4 |
| issue list, 30 issues | blab | 4.7 | 1.2 | 7.5 |
|  | glab | 53.5 | 48.3 | 60.5 |
| ci list | blab | 2.8 | 1.2 | 7.2 |
|  | glab | 49.2 | 46.8 | 59.9 |
| release list | blab | 3.7 | 1.2 | 7.5 |
|  | glab | 49.5 | 46.7 | 58.1 |
| release view | blab | 2.3 | 1.1 | 7.1 |
|  | glab | 48.2 | 46.2 | 58.1 |
| repo view | blab | 6.6 | 1.9 | 7.1 |
|  | glab | 55.4 | 48.1 | 58.0 |
| --version | blab | 0.5 | 0.0 | 3.9 |
|  | glab | 37.5 | 34.2 | 51.4 |

## Other sizes, two processors

The same with other contents and sizes, on two processors, which weren't looked at while making blab faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one project | blab | 5.5 | 1.5 | 7.1 |
|  | curl | 15.2 | 13.8 | 13.4 |
|  | xh | 25.7 | 24.3 | 8.4 |
|  | glab | 62.3 | 42.7 | 57.4 |
| api, one project, --jq | blab | 5.5 | 1.4 | 7.4 |
|  | curl | 15.1 | 15.5 | 13.4 |
|  | xh | 26.1 | 26.1 | 8.4 |
|  | glab | 62.4 | 42.4 | 57.4 |
| api, 12 merge requests | blab | 6.8 | 1.7 | 7.1 |
|  | curl | 16.1 | 13.4 | 13.4 |
|  | xh | 27.9 | 25.3 | 8.4 |
|  | glab | 65.3 | 43.1 | 57.2 |
| api, 12 merge requests, --jq | blab | 6.8 | 1.6 | 7.5 |
|  | curl | 16.6 | 16.0 | 13.4 |
|  | xh | 27.9 | 26.6 | 8.5 |
|  | glab | 65.5 | 44.2 | 57.8 |
| api, 37 merge requests | blab | 8.9 | 1.6 | 7.5 |
|  | curl | 19.2 | 15.0 | 13.4 |
|  | xh | 28.6 | 24.8 | 8.5 |
|  | glab | 66.3 | 43.7 | 57.4 |
| api, 37 merge requests, --jq | blab | 9.2 | 1.6 | 7.9 |
|  | curl | 20.4 | 17.8 | 13.4 |
|  | xh | 30.7 | 27.8 | 8.5 |
|  | glab | 68.5 | 45.4 | 58.1 |
| api, 700 merge requests | blab | 78.7 | 2.4 | 13.6 |
|  | curl | 87.1 | 15.8 | 13.4 |
|  | xh | 98.4 | 28.2 | 10.2 |
|  | glab | 135 | 44.4 | 57.2 |
| api, 700 merge requests, --jq | blab | 75.2 | 4.0 | 13.8 |
|  | curl | 105 | 45.6 | 13.5 |
|  | xh | 123 | 53.3 | 12.2 |
|  | glab | 155 | 68.1 | 66.4 |
| api --paginate, 7 pages, --jq | blab | 22.4 | 4.4 | 7.6 |
|  | glab | 78.8 | 48.0 | 58.4 |
| api graphql | blab | 5.7 | 1.5 | 7.2 |
|  | curl | 15.2 | 13.7 | 13.4 |
|  | glab | 64.0 | 43.0 | 57.4 |
| mr view, title and state | blab | 2.5 | 1.1 | 7.2 |
|  | glab | 51.7 | 40.3 | 58.8 |
| mr view, 130 comments | blab | 27.7 | 4.5 | 7.9 |
|  | glab | 73.7 | 44.0 | 58.9 |
| mr list | blab | 5.7 | 1.2 | 7.8 |
|  | glab | 55.7 | 41.0 | 58.8 |
| mr list, 12 items | blab | 3.6 | 1.2 | 7.2 |
|  | glab | 53.0 | 40.2 | 60.5 |
| mr list, 37 items, --jq | blab | 6.2 | 1.2 | 8.0 |
|  | glab | 57.2 | 43.7 | 59.3 |
| mr diff, 500 KB | blab | 28.5 | 2.1 | 10.0 |
|  | glab | 77.7 | 45.1 | 61.0 |
| issue view, with 12 comments | blab | 3.9 | 1.5 | 7.1 |
|  | glab | 51.0 | 40.5 | 58.5 |
| issue list, 12 issues | blab | 3.3 | 1.2 | 7.4 |
|  | glab | 52.5 | 41.1 | 60.5 |
| ci list | blab | 2.9 | 1.1 | 7.2 |
|  | glab | 50.6 | 40.1 | 60.4 |
| release list | blab | 3.8 | 1.2 | 7.5 |
|  | glab | 51.8 | 39.8 | 58.1 |
| release view | blab | 2.4 | 1.1 | 7.1 |
|  | glab | 51.5 | 40.8 | 58.4 |
| repo view | blab | 6.8 | 1.8 | 7.1 |
|  | glab | 58.1 | 41.5 | 58.2 |
| --version | blab | 0.5 | 0.0 | 3.9 |
|  | glab | 40.8 | 30.0 | 51.6 |
<!-- /numbers -->
