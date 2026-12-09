# NCF CTF

Seven browser-based challenges are available from the project hub. Flag
submissions are verified server-side; Challenge 7 also receives its flag from
the server after authentication.

## Run

Python 3 is required. Keep the Challenge 7 flag in the environment rather than
committing it to the repository:

```sh
export CTF_FLAG='replace-with-your-challenge-flag'
python3 'ctf g/app_server.py'
```

Then open `http://127.0.0.1:8000`. Challenge 7 starts at the CyberSeek landing
page; the `© 2023 Kiran` link opens the flag submission page. The flag is
verified against `CTF_FLAG` on the server, and completion is recorded only
after a correct submission. The server binds to localhost by default and serves
both sites under one origin, so progress uses the shared browser tracker. Set
`PORT` to change the port or `CTF_HOST` to change the bind address.

## Deploy to Vercel

Vercel serves the static pages and runs `api/authenticate.py` as the
`/api/authenticate` serverless function. In the Vercel project settings, add
`CTF_FLAG` as an environment variable for Production (and Preview too if you
test preview deployments), then deploy or redeploy the project. Do not put the
real flag in a tracked file. The optional `CTF_AUTH_NAME` variable changes the
expected Challenge 7 answer; it defaults to `Kevin Mitnick`.

Challenges 1-7 are checked by `/api/verify_flag`; Challenge 7 uses the
`CTF_FLAG` value. Add a second **Secret** named
`CHALLENGE_FLAGS` containing a JSON object with one answer per challenge, for
example this format with your actual values filled in:

```json
{"challenge1":"<answer 1>","challenge2":"<answer 2>","challenge3":"<answer 3>","challenge4":"<answer 4>","challenge5":"<answer 5>","challenge6":"<answer 6>"}
```

Set both `CTF_FLAG` and `CHALLENGE_FLAGS` for each environment where you want
the corresponding challenges to work. The answers are no longer in the shared
`main.js`; keep the JSON value in Vercel's Secret field, not in this repository.

The CyberLock page at `/ctf%20g/last.html` submits to the same-origin
`/api/authenticate` endpoint. All flag submissions use `/api/verify_flag`. If a
function returns 404, check that the
Vercel project's Root Directory is the repository root and that the deployment
includes the `api/` directory.

## Tests

```sh
cd 'ctf g'
python3 -m unittest -v test_app_server.py
```

For local use of Challenges 1-6, set `CHALLENGE_FLAGS` to the same JSON object
in the shell before starting `app_server.py`.