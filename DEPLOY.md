# Deploying the simulator

The app runs on a Linux server, and a Cloudflare Tunnel exposes it at a public
address (for example `https://ballsim.yourdomain.com`). The server needs no open
ports, and any device with a browser can use it, a Chromebook included.

## 1. Install and test the app on the server

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh     # installs uv to ~/.local/bin
git clone https://github.com/chrisvaughn/ball-physics-sim.git
cd ball-physics-sim
uv sync
uv run streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

Check it from the server with `curl -s localhost:8501 | head`, then stop it with Ctrl+C.

## 2. Keep it running with systemd

`deploy/ballsim.service` starts the app at boot and restarts it if it crashes.

1. Edit the file and replace every `YOURUSER` with the account that cloned the repo.
   If `which uv` doesn't print `~/.local/bin/uv`, fix the `ExecStart` path too.
2. Install it:

   ```bash
   sudo cp deploy/ballsim.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now ballsim
   systemctl status ballsim          # should say "active (running)"
   journalctl -u ballsim -f          # logs, if something goes wrong
   ```

The app listens only on `127.0.0.1`, so only the tunnel can reach it.

## 3. Expose it with a Cloudflare Tunnel

In the Cloudflare dashboard:

1. Go to **Zero Trust → Networks → Tunnels → Create a tunnel**, and choose **Cloudflared**.
2. Name it (for example `ballsim`). Copy the install command it shows, which looks like
   `sudo cloudflared service install <token>`, and run it on the server. This installs
   `cloudflared` as its own service.
3. Under **Public Hostname**, add a hostname such as `ballsim.yourdomain.com`.
   Set **Service** to `HTTP` and `localhost:8501`.

Cloudflare creates the DNS record for you. Streamlit uses websockets, and the tunnel
passes them through without extra settings.

### Optional: limit who can use it

As set up above, anyone with the link can use the app. To restrict it, go to
**Zero Trust → Access → Applications**, add a self-hosted application for the
hostname, and allow only specific email addresses. Visitors then sign in with a
one-time PIN sent to their email.

## Updating

Run this on the server:

```bash
cd ~/ball-physics-sim && git pull
```

Changes to `physics.py` and `presets.py` apply on the next **Run**, with no restart.
For changes to the other files or to dependencies, run `uv sync`, then
`sudo systemctl restart ballsim`.

## Before the presentation

- Open the address on the Chromebook while it is on the school's Wi-Fi, in case the
  network blocks new domains.
- Do one Run, to confirm the page loads and works.
