# amintronics.uk

The editable site is in [public/](public/). It starts with the eight original files from the [Developer Dark template](https://github.com/debgotwired/clean-and-personal/tree/feecea6525b646769bdf18eb205fd3cc28ef5853/templates/02-developer-dark). The upstream license is in [LICENSE](LICENSE).

## Edit and deploy

Edit [public/index.html](public/index.html) for the content, [public/styles.css](public/styles.css) for the design, and [public/script.js](public/script.js) for the animations. Open the HTML file locally to preview changes.

Push to `main` or merge a pull request into it. The [Deploy production workflow](https://github.com/amtronics/amintronics.uk/actions/workflows/deploy.yml) starts on that push. It asks the VPS to publish the commit, then checks that the public HTTPS homepage matches the committed HTML. You can also run the workflow manually on `main`. To roll back, revert the change on `main`.

Both [amintronics.uk](https://amintronics.uk/) and [home.amintronics.uk](https://home.amintronics.uk/) serve the same release.

## VPS deployment

GitHub Actions uses the repository variable `VPS_HOST`, the Actions secret `VPS_DEPLOY_KEY`, and the pinned SSH host key in [deploy/known_hosts](deploy/known_hosts). The VPS restricts the Actions key to the [deployment trigger](deploy/trigger.sh). That command accepts a commit SHA and starts the matching [systemd service](deploy/amintronics-deploy@.service).

The unprivileged service fetches `main` with a separate repository-specific, read-only key and checks that its tip matches the requested commit. It validates `public/` and atomically switches Caddy to the release. Failed fetches or validation leave the previous release online. The service retains the previous release alongside the current one.

- Show the live commit with `readlink /opt/caddy/conf/amintronics-public/releases/current`.
- Inspect a deployment with `journalctl -u "amintronics-deploy@<commit-sha>.service"`.
- The VPS administrator installs changes to `deploy/trigger.sh`, `deploy/publish.sh`, and the service unit in `/usr/local/libexec/amintronics-actions-trigger`, `/usr/local/libexec/amintronics-publish`, and `/etc/systemd/system/` respectively.
