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

## Tests

```sh
cd 'ctf g'
python3 -m unittest -v test_app_server.py
```