<!-- numbers -->
Fastest in 46 of 46 tests, tied in 0, behind in 0. Least memory in 46 of 46 tests, tied in 0, behind in 0.

Behind in time: nowhere.

Behind in memory: nowhere.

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
| mr view, 250 comments | 4 REST | 14 REST |  |  |
| mr list | 1 REST | 1 REST |  |  |
| mr list, 30 items | 1 REST | 1 REST |  |  |
| mr list, 100 items, --jq | 1 REST | 1 REST |  |  |
| mr diff, 300 KB | 2 REST | 3 REST |  |  |
| issue view, with 30 comments | 2 REST | 3 REST |  |  |
| issue list, 30 issues | 1 REST | 1 REST |  |  |
| ci list | 1 REST | 1 REST |  |  |
| release list | 1 REST | 1 REST |  |  |
| release view | 1 REST | 1 REST |  |  |
| repo view | 2 REST | 2 REST |  |  |

## Every row

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one project | blab | 5.3 | 1.4 | 7.0 |
|  | curl | 14.3 | 12.9 | 13.4 |
|  | xh | 24.2 | 23.1 | 8.1 |
|  | glab | 55.0 | 46.6 | 56.9 |
| api, one project, --jq | blab | 5.3 | 1.5 | 7.1 |
|  | curl | 14.1 | 14.2 | 13.4 |
|  | xh | 24.2 | 24.7 | 8.1 |
|  | glab | 55.0 | 46.7 | 57.2 |
| api, 30 merge requests | blab | 8.3 | 1.5 | 7.0 |
|  | curl | 17.0 | 12.8 | 13.4 |
|  | xh | 27.1 | 23.4 | 8.2 |
|  | glab | 58.6 | 47.4 | 57.1 |
| api, 30 merge requests, --jq | blab | 8.2 | 1.4 | 7.2 |
|  | curl | 17.1 | 14.4 | 13.4 |
|  | xh | 27.5 | 25.3 | 8.2 |
|  | glab | 58.5 | 47.0 | 57.8 |
| api, 100 merge requests | blab | 14.2 | 1.5 | 7.0 |
|  | curl | 22.7 | 12.5 | 13.4 |
|  | xh | 33.3 | 23.6 | 8.4 |
|  | glab | 64.5 | 46.8 | 56.9 |
| api, 100 merge requests, --jq | blab | 14.4 | 1.5 | 7.4 |
|  | curl | 25.4 | 17.2 | 13.4 |
|  | xh | 35.7 | 27.4 | 8.4 |
|  | glab | 67.1 | 49.0 | 58.2 |
| api, 1000 merge requests | blab | 90.3 | 1.6 | 9.6 |
|  | curl | 102 | 15.2 | 13.4 |
|  | xh | 113 | 26.5 | 10.7 |
|  | glab | 144 | 49.4 | 57.2 |
| api, 1000 merge requests, --jq | blab | 92.3 | 2.5 | 9.9 |
|  | curl | 132 | 51.7 | 16.5 |
|  | xh | 145 | 61.5 | 16.4 |
|  | glab | 170 | 83.0 | 68.8 |
| api --paginate, 10 pages, --jq | blab | 43.9 | 5.3 | 7.2 |
|  | glab | 96.5 | 61.8 | 61.8 |
| api graphql | blab | 5.6 | 1.4 | 7.0 |
|  | curl | 14.0 | 12.3 | 13.4 |
|  | glab | 56.4 | 46.5 | 57.2 |
| mr view, title and state | blab | 2.3 | 1.1 | 7.2 |
|  | glab | 45.7 | 44.0 | 58.2 |
| mr view, 250 comments | blab | 19.6 | 2.6 | 8.1 |
|  | glab | 105 | 49.9 | 59.1 |
| mr list | blab | 5.2 | 1.1 | 7.6 |
|  | glab | 48.9 | 45.2 | 58.6 |
| mr list, 30 items | blab | 5.0 | 1.1 | 7.4 |
|  | glab | 49.0 | 45.4 | 60.6 |
| mr list, 100 items, --jq | blab | 11.6 | 1.2 | 8.5 |
|  | glab | 60.1 | 53.3 | 61.4 |
| mr diff, 300 KB | blab | 16.0 | 1.5 | 8.1 |
|  | glab | 60.5 | 46.8 | 59.8 |
| issue view, with 30 comments | blab | 4.1 | 1.4 | 7.2 |
|  | glab | 47.3 | 44.3 | 58.4 |
| issue list, 30 issues | blab | 4.3 | 1.1 | 7.4 |
|  | glab | 48.7 | 45.8 | 60.4 |
| ci list | blab | 2.6 | 1.1 | 7.2 |
|  | glab | 45.3 | 43.9 | 60.1 |
| release list | blab | 3.4 | 1.1 | 7.4 |
|  | glab | 46.3 | 44.0 | 58.0 |
| release view | blab | 2.2 | 1.1 | 7.1 |
|  | glab | 45.1 | 43.8 | 58.2 |
| repo view | blab | 6.4 | 1.8 | 7.0 |
|  | glab | 51.0 | 45.3 | 57.8 |
| --version | blab | 0.4 | 0.0 | 2.6 |
|  | glab | 35.6 | 32.7 | 51.4 |

## Other sizes, two processors

The same with other contents and sizes, on two processors, which weren't looked at while making blab faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one project | blab | 5.3 | 1.5 | 6.9 |
|  | curl | 13.6 | 12.5 | 13.4 |
|  | xh | 23.5 | 22.9 | 8.1 |
|  | glab | 55.5 | 39.8 | 57.5 |
| api, one project, --jq | blab | 5.3 | 1.4 | 7.1 |
|  | curl | 14.1 | 14.6 | 13.4 |
|  | xh | 23.9 | 24.3 | 8.1 |
|  | glab | 56.4 | 39.6 | 57.8 |
| api, 12 merge requests | blab | 6.5 | 1.4 | 7.0 |
|  | curl | 15.1 | 12.7 | 13.4 |
|  | xh | 24.8 | 22.9 | 8.1 |
|  | glab | 57.2 | 39.8 | 57.4 |
| api, 12 merge requests, --jq | blab | 6.5 | 1.5 | 7.2 |
|  | curl | 15.5 | 14.9 | 13.4 |
|  | xh | 25.5 | 24.5 | 8.2 |
|  | glab | 58.0 | 39.7 | 57.6 |
| api, 37 merge requests | blab | 8.8 | 1.4 | 6.9 |
|  | curl | 17.6 | 12.8 | 13.4 |
|  | xh | 27.6 | 23.2 | 8.2 |
|  | glab | 60.0 | 39.4 | 57.4 |
| api, 37 merge requests, --jq | blab | 8.9 | 1.4 | 7.2 |
|  | curl | 18.2 | 15.5 | 13.4 |
|  | xh | 27.8 | 24.6 | 8.4 |
|  | glab | 61.4 | 40.4 | 58.2 |
| api, 700 merge requests | blab | 67.9 | 1.6 | 8.5 |
|  | curl | 77.2 | 13.6 | 13.3 |
|  | xh | 87.3 | 25.3 | 9.9 |
|  | glab | 122 | 41.8 | 57.3 |
| api, 700 merge requests, --jq | blab | 68.9 | 2.0 | 8.9 |
|  | curl | 97.5 | 40.9 | 13.4 |
|  | xh | 111 | 50.1 | 12.2 |
|  | glab | 142 | 66.0 | 66.5 |
| api --paginate, 7 pages, --jq | blab | 21.1 | 3.8 | 7.2 |
|  | glab | 70.0 | 43.8 | 58.6 |
| api graphql | blab | 5.5 | 1.4 | 7.1 |
|  | curl | 14.1 | 12.7 | 13.4 |
|  | glab | 57.3 | 39.6 | 57.5 |
| mr view, title and state | blab | 2.4 | 1.1 | 7.2 |
|  | glab | 46.5 | 37.0 | 58.6 |
| mr view, 130 comments | blab | 10.3 | 2.0 | 7.6 |
|  | glab | 66.2 | 40.1 | 58.8 |
| mr list | blab | 5.2 | 1.1 | 7.6 |
|  | glab | 49.5 | 38.3 | 58.6 |
| mr list, 12 items | blab | 3.4 | 1.1 | 7.2 |
|  | glab | 47.5 | 37.4 | 60.6 |
| mr list, 37 items, --jq | blab | 5.8 | 1.1 | 7.8 |
|  | glab | 50.9 | 39.1 | 59.2 |
| mr diff, 500 KB | blab | 25.2 | 1.5 | 8.4 |
|  | glab | 71.3 | 41.2 | 60.9 |
| issue view, with 12 comments | blab | 3.8 | 1.4 | 7.1 |
|  | glab | 46.4 | 37.2 | 58.5 |
| issue list, 12 issues | blab | 3.1 | 1.1 | 7.2 |
|  | glab | 47.5 | 38.0 | 60.6 |
| ci list | blab | 2.7 | 1.1 | 7.2 |
|  | glab | 46.1 | 36.8 | 60.1 |
| release list | blab | 3.4 | 1.1 | 7.2 |
|  | glab | 46.8 | 36.6 | 58.1 |
| release view | blab | 2.2 | 1.1 | 7.1 |
|  | glab | 45.7 | 36.8 | 58.4 |
| repo view | blab | 6.5 | 1.8 | 7.0 |
|  | glab | 51.4 | 38.4 | 58.2 |
| --version | blab | 0.4 | 0.0 | 2.6 |
|  | glab | 36.3 | 27.5 | 51.5 |
<!-- /numbers -->
