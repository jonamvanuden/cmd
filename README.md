# cmd — cmd.stopslop.so

The command center for my agents. It's a login-protected site on HW, built with the Python standard library only.

## Login

The login is read from an env file. On the server that's `/etc/cmd/cmd.env`, created by the first deploy and never overwritten:

```
CMD_USER=jonam
CMD_PASSWORD=power
CMD_SECRET=<random, signs the session cookie>
CMD_PORT=8710
```

Edit it, then `systemctl restart cmd-center`. Changing `CMD_SECRET` or `CMD_USER` logs everyone out.

- Sessions last 7 days. The cookie is HttpOnly, SameSite=Strict, and Secure behind HTTPS.
- After 5 failed logins from one IP within 15 minutes, that IP is blocked until the window passes.
- The login is only ever served over HTTPS. Until the certificate exists, nginx answers 503.

## Deploy

Every push to `main` runs `.github/workflows/deploy.yml`:
1. Run the unit tests.
2. SSH to HW (`root@159.195.143.94`).
3. Pull into `/srv/cmd`.
4. Run `deploy/setup-server.sh`. It sets up the env file, the user `cmd`, the systemd unit `cmd-center` and the nginx site, and requests the certificate with certbot.

One-time setup:
- **DNS:** add an `A` record `cmd.stopslop.so` → `159.195.143.94`. You can skip this if a `*` wildcard record already exists.
- **Repo secret `SSH_KEY`:** the same private key as stopslopv2 (`~/.ssh/gh_actions` on HW).

## Local

```bash
cp .env.example .env          # then set CMD_ENV_FILE=.env or keep it in the folder
python3 -m app.server         # http://127.0.0.1:8710
python3 -m unittest discover -s tests -t . -v
```

## Operations

```bash
journalctl -u cmd-center -f
systemctl restart cmd-center
```
