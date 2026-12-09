# NCF CTF

Seven browser-based challenges are available from the project hub. Challenges
1-6 are static; Challenge 7 uses a small Python server to issue its flag.

## Run

Python 3 is required. Keep the Challenge 7 flag in the environment rather than
committing it to the repository:

```sh
export CTF_FLAG='replace-with-your-challenge-flag'
python3 'ctf g/app_server.py'
```

Then open `http://127.0.0.1:8000`. Challenge 7 starts at the CyberSeek landing
page and follows its linked pages to the final CyberLock authentication. The
server binds to localhost by default and serves both sites under one origin, so
completion is recorded in the same browser progress tracker. Set `PORT` to
change the port or `CTF_HOST` to change the bind address.

## Deploy to Vercel

Vercel serves the static pages and runs `api/authenticate.py` as the
`/api/authenticate` serverless function. In the Vercel project settings, add
`CTF_FLAG` as an environment variable for Production (and Preview too if you
test preview deployments), then deploy or redeploy the project. Do not put the
real flag in a tracked file. The optional `CTF_AUTH_NAME` variable changes the
expected Challenge 7 answer; it defaults to `Kevin Mitnick`.

The CyberLock page at `/ctf%20g/last.html` submits to the same-origin
`/api/authenticate` endpoint. If the function returns 404, check that the
Vercel project's Root Directory is the repository root and that the deployment
includes the `api/` directory.

## Tests

```sh
cd 'ctf g'
python3 -m unittest -v test_app_server.py
```