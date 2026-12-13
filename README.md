# amintronics.uk

The editable site is in [public/](public/). It starts with all eight original files from the [Developer Dark template](https://github.com/debgotwired/clean-and-personal/tree/feecea6525b646769bdf18eb205fd3cc28ef5853/templates/02-developer-dark). The upstream license is included in [LICENSE](LICENSE).

## Personalise and publish

Edit [public/index.html](public/index.html) to change the name, tagline, social links, experience, projects, and writing. The appearance is in [public/styles.css](public/styles.css), and the animations are in [public/script.js](public/script.js). Open the HTML file locally to preview the page.

Push to `main` or merge a pull request into it. The VPS checks GitHub every minute using a private, read-only deploy key for this repository. It publishes the contents of `public/` together and switches Caddy to the new release atomically. A failed fetch or validation leaves the previous release online. Revert a commit on `main` to publish the earlier version.

Both [amintronics.uk](https://amintronics.uk/) and [home.amintronics.uk](https://home.amintronics.uk/) serve the same release.

## VPS operations

The [deploy/](deploy/) directory contains the installed script and systemd units. Changes to these files require a separate installation by the VPS administrator.

- Check the schedule with `systemctl list-timers amintronics-deploy.timer`.
- Check deployments with `journalctl -u amintronics-deploy.service -n 20`.
- Run an immediate check with `sudo systemctl start amintronics-deploy.service`.
- Read the live commit with `readlink /opt/caddy/conf/amintronics-public/releases/current`.

Caddy serves static files from its configuration mount. The Git clone and deploy key are stored outside that mount in `/var/lib/amintronics-deploy/`.
