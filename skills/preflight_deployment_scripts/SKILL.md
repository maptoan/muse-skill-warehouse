# Preflight deployment scripts

## Discover the target facts first

- Read the live service definition before you write the script and record the service user, working directory, start command and environment source.

- Resolve every binary the script needs as the service user, because a path that exists for root or for an interactive login can be missing for the service.

- Read the sandbox settings on the service, including home protection, private temporary directories and read write path limits, and check each path the script writes against them.

- Check that build tools have a writable temporary and cache directory owned by the service user, since a build can fail on a read only cache even when the final directory is writable.

- Inventory the state that must survive the update, such as key pools, databases, uploads and configuration, by name and count only. Never print secret values while you check them.

- Confirm required runtime settings such as the production environment flag in the service definition itself, not only in an interactive shell.

- Inventory every dependency process the user visible path needs, such as a browser worker, queue worker, tunnel, probe or model bridge, and record how each one starts and which request path proves it works.

- Inventory every authentication layer and every log filter that touches the service, including edge basic authentication, application login responses, rate limit jails and secret header filters, and record which layer each log line belongs to.

- Inventory every client origin that already reaches the service when the deployment changes a domain, scheme, port or API base, including the old domain, installed progressive web apps and service worker scopes, bookmarks and embedded links.

## Make the script stop before it can strand the service

- Run every discovery check again inside the script before it stops the service, and exit with the old service still running when a binary, path or state item is missing.

- Create a timestamped backup before any replacement, verify the backup can be read, and record the exact rollback command beside the backup path.

- Add a failure path that restarts the previous service version when a later step fails, and test that path on a harmless failure before the real run.

- Generate JSON and other structured files with a real encoder instead of shell string building, so quotes and special characters cannot corrupt the file.

- Make each step safe to run twice, with atomic file replacement and no blind appends, so a rerun after a partial failure converges instead of compounding damage.

- Carry state over explicitly and verify the carried counts after the copy, because a fresh directory can silently start with an empty key pool or configuration.

## Review the script before its first run

- Give the finished script one independent review pass before anyone runs it, and require the reviewer to check each target fact against the line that depends on it.

- Ask the reviewer to hunt for secret leakage in logs and output, quoting traps in generated files, root owned artifacts the service cannot read, and steps that stop the service before their preconditions hold.

- Ask the reviewer to hunt for dependency processes with no autostart path, secret headers that reach a log before the filter strips them, and rate limit filters that count application login responses as edge authentication failures.

- Run a syntax check and a dry run of the preflight section, then simulate one missing binary and confirm the script exits before stopping the service.

- Fix every review finding in the script itself and repeat the review on the changed lines, instead of handing the user a list of manual corrections.

## Keep existing clients working through a rename

- Treat a redirect from an old origin to a new origin as a cross origin read for browser fetches, because a page loaded from the old origin that follows a redirect to the new origin needs cross origin permission for the old origin before it can read the response.

- Test the old origin path before the rename ships by loading a page from the old origin and running its real data fetch through the redirect, including any self check or first data request the page makes on load.

- Grant cross origin read permission to the named old origins only, and keep a negative test that an unrelated origin is still refused after the grant.

- Check the service worker and installed app update path from the old origin, and decide explicitly whether old installs update in place or stay on the current version until reinstall, then record that outcome for the user.

- Check that the redirect preserves the request method and headers the client sends, and include a preflight request in the test when the client sends custom headers or credentials.

- Repeat the old origin fetch test from outside the host after the run, and treat a browser fetch failure on the old origin as a failed verification even when the new origin passes every check.

## Walk the exact user journey on every variant before handover

- Inventory every user-facing variant the deployment ships, such as the full app, a lite build for old devices and an installed app, and test each variant separately because a pass on one variant proves nothing about another.

- Label every link you hand over with its variant and the device it is for, and never send two near-identical addresses without that label, because the user cannot tell a lite address from the normal one by the path alone.

- Submit every real form end to end from a fresh session, including the sign-in code request, because a form page that loads can still reject its first submit on an expired form session or a stale token.

- Exercise the core action to completion on each variant, such as searching, opening an item and playing media until playback actually advances on each source, because a player shell or a detail page that renders is not proof the action works.

- Inspect the rendered variant at its target viewport or old browser emulation, including cover images and layout, because a lite build can crop artwork or break layout while every request still returns success.

- After a fix, repeat the whole journey on every variant before you ask the user to retry, and add the exact item, source and device the user reported to the regression checks.

- Name any step you cannot test yourself, such as playback on the user's phone or an old browser you cannot run, label it unverified in the handover and ask the user to confirm that one step instead of declaring the deployment done.

## Deliver an openable preview and an independent media fallback

- Deliver a preview as a standalone page or space with its opening card or link in the same message, and say exactly what to tap, because an audit pass and a screenshot do not prove the user can open an in-message card.

- Treat device, browser and network condition as part of the variant, including a DNS filter on or off exactly as the user actually browses, and record the condition beside each journey result.

- Read the server journal for the user session before you attribute a playback failure to the user network, DNS or filter, and correct that hypothesis openly when the session evidence or the user condition rules it out.

- Compare playback options row by row against the reference app or previous version, covering server, language and quality labels, and make any deduplication key include every label that distinguishes one option from another so distinct choices are never merged away.

- Keep the server and episode selectors visible beside the player in the selected state, never buried below recommendation rows or lazy loaded content.

- Pin the selected state layout as an invariant, with the player first, server and episode controls next and same genre or recommendation rows below, and test it after selecting a title and after lazy rows load so nothing inserts above or pushes the player down.

- Map every server and fallback player to its upstream source, manifest and host before handover, because a fallback that loads the same dead manifest as the primary path is the same failure wearing another label.

- Bound every spinner with a timeout that ends in a visible play control, a manual source switch or an automatic move to a different source for the same title and episode, and verify the fallback actually advances playback instead of only resolving or returning page HTML.

- Report the preview opening result, the device browser and network condition tested, the option parity result, the selected state layout result and the fallback independence result beside the variant journey result.

## Exercise the real messaging platform path before handover

- Inventory every ingress shape the platform can deliver for the feature, such as a caption command, a document with a caption, a reply or quote of an older message, an album or media group, a forwarded message, and the same command in a private chat and in a group, and test each advertised shape separately because a handler unit test and a golden local file prove processing only, not delivery.

- Drive at least one real platform update per shape through the deployed service from a test chat or your own account before handover, and label any shape you cannot drive that way unverified in the handover instead of declaring the feature done on container health, menu registration and test counts.

- Verify the file download path exactly as the deployed containers see it, including paths returned by a local bot API server, shared mounts between containers and size limits, because a file that opens from a local test path can still be refused on every real shape when the returned path belongs to another container.

- Treat grouped input as separate updates that can arrive in any order, with the caption on any member and members arriving before the caption, so buffer unmatched members briefly, accept caption case variants, acknowledge receipt immediately and never drop a group silently.

- Check what the platform lets the service see and do in each chat type before handover, including privacy mode visibility of group messages and the admin or delete permission a cleanup step needs, and test the group shape with those settings as they really stand.

- Walk the whole message lifecycle in the real chat and confirm exactly one status message, a result that stands alone instead of quoting a command or status message slated for deletion, and deletion only after the result sends successfully.

- Classify forwarded input by origin before any deletion, so a re-forward inside the same chat, a forward from another chat and a hidden origin each get their intended treatment, and never delete the original message at the source.

- Inspect the rendered reply in the platform client, including bold, lists and special characters, because markup written for another surface can reach the user as literal characters while every test on the raw text passes.

- Test each stated limit at the boundary and one step past it through the real shape, such as album member count, document pages and file size, and confirm the over limit case is refused with a visible message rather than silence.

- After a fix, repeat the whole ingress matrix through the real platform before you ask the user to retry, not only the shape that failed and not only the regression count, because the first patch in this failure shape left the user error unchanged.

## Match sibling commands and live help before handover

- Name the closest sibling command or feature before you build the variant, and compare the two row by row for entry shape, collect session, buttons, cancel and expiry, status messages, keep and delete treatment of forwarded input, origin classification, what stays after failure, limits, and help and documentation entries.

- Record every difference from the sibling as intentional with its reason, or fix it in the same package, because a gap the user can see in daily use such as missing delete and keep treatment or a missing cancel button reads as a defect until a decision says otherwise.

- Update the general help, the topic help, the command menu and the documentation in the same deployment as the feature, and never hand over first and wait for the user to ask for the help update.

- Read the help text back from the deployed service and check every button label, limit, expiry and branch it names against the interface the user actually gets, including the incomplete and failure branches.

- Confirm the general help and menu do not advertise the feature while its flag is off, and pin the new help lines with a test so a later edit cannot drop them silently.

- Report the sibling you compared against, each intentional difference, and the live help result beside the ingress result, so help and parity never pass by association with a green deployment.

## Verify from outside after the run

- Confirm the service is active, then check the public surface from outside the host, including the home page, the health or diagnostics endpoint and the security headers.

- Exercise the real request path of every dependency process separately, and treat an active service and a green health endpoint as no proof that a browser worker, tunnel or model bridge path works.

- Restart the service or reboot the host in a controlled step when the user approves it, then confirm every dependency process returns without a manual start and its real path passes again.

- Record recovery as unverified when no restart or reboot test is approved, and name the test still owed instead of declaring the deployment fully verified.

- Scan the service log, the edge log and the system journal for secret values and secret headers after the first real probe, and require a count of zero before you declare acceptance.

- Purge and rotate any secret found in a log, fix the filter that let it through, and rescan every log store on every host in the path before you report the deployment clean.

- Test the legitimate first login flow through every rate limit and ban filter, including the application login responses a normal page load produces, and confirm the legitimate user is not banned.

- Count only edge authentication failures toward an edge ban threshold, using the challenge header and path scope that mark that layer, and keep application login failures under the application lockout that owns them.

- Run one negative check that must fail, such as a write without credentials, and confirm it is refused.

- Read the service log for the first minutes after start and compare the reported version and state counts with the preflight inventory.

- Report the old origin fetch result, the service worker outcome and the unrelated origin refusal beside the new origin checks, and name any old install that must reinstall to receive updates.

- Report the backup path, the version now running, each external check result, each dependency path result, the restart or reboot outcome, the secret scan count, the legitimate login test result, the journey result per variant and per step, the preview opening and media fallback independence results, the messaging ingress result per shape, the sibling parity differences and live help result, and anything still unverified, so a variant that was never walked reads as unverified rather than passing by association, and add any new failure shape to the preflight list before the next update.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with skill hệ thống tương ứng (Custom Connectors and MCPs), or build a custom connector.

## Alternatives for better results

- Rehearse the script on a staging clone of the target when one exists, and treat any rehearsal failure as a preflight finding rather than a staging quirk.

- Ask the user to paste the output of read only discovery commands when you cannot reach the host yourself, and write the script from that output instead of from assumptions.

- Split a large update into separate discovery, backup, replace and verify scripts when one file would hide which stage failed.
