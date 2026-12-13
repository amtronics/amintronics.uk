# amintronics.uk

The personal landing page at [amintronics.uk](https://amintronics.uk/). [home.amintronics.uk](https://home.amintronics.uk/) serves the same release.

## Edit and publish

Edit `public/index.html` for the page text, styles, and signal graphic. Put additional static assets in `public/` and reference them with relative URLs. Open the HTML file locally to preview it.

Push to `main` or merge a pull request into it. The VPS checks GitHub every minute with a repository-specific, read-only SSH key. It publishes the contents of `public/` as a single release, then switches Caddy to that release atomically. If a fetch or validation fails, the previous site stays online. Revert a commit on `main` to deploy the earlier version.

## Deployment on the VPS

The files in `deploy/` are the installed deployment script and systemd units. The website deploys automatically. Changes to the deployment script or units require a separate installation by the VPS administrator.

- Check the schedule with `systemctl list-timers amintronics-deploy.timer`.
- Check the last deployment with `journalctl -u amintronics-deploy.service -n 20`.
- Deploy immediately with `sudo systemctl start amintronics-deploy.service`.
- Read the live commit with `readlink /opt/caddy/conf/amintronics-public/releases/current`.

Caddy serves the current release from its existing configuration mount. The Git repository and private deploy key live outside that mount in `/var/lib/amintronics-deploy/`.
