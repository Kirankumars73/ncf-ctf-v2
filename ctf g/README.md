# CyberLock CTF

The flag is provided only by the Python server after the challenge name is
submitted. Keep the real flag in the process environment; do not put it in the
HTML, JavaScript, or this repository.

From the project root, set the challenge flag and start the integrated site:

```sh
export CTF_FLAG='replace-with-your-challenge-flag'
python3 'ctf g/app_server.py'
```

Open `http://127.0.0.1:8000` for the challenge hub. Challenge 7 is linked there
and reports completion after the flag is submitted correctly. Run the endpoint and
static-integration tests from this directory with:

```sh
python3 -m unittest -v test_app_server.py
```

For Vercel deployment, see the project-root README. Vercel uses
`api/authenticate.py` for `/api/authenticate` and `api/verify_flag.py` for
flag validation. Configure `CTF_FLAG` and the JSON `CHALLENGE_FLAGS` object as
Vercel Secrets, then redeploy. The local HTTP server binds to localhost by
default. This is a small CTF challenge server, not a general-purpose production
authentication system.