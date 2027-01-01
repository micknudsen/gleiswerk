# gleiswerk

gleiswerk is a project for following a train across a Märklin layout.
As the locomotive enters the next section, the operator should still see
the previous section occupied until the last detectable wagon clears it.

The [first milestone](docs/design.md#milestone-1--follow-one-train) covers
a terminal feedback monitor, a browser simulator, custom worlds and
read-only tracking through a CS3+. The operator drives the train.

Development builds include the [terminal monitor](docs/feedback.md#terminal-monitor)
and a browser view of the bundled example. Physical verification is pending.

See the [glossary](GLOSSARY.md), [design decisions](docs/adr/),
[contribution guide](.github/CONTRIBUTING.md) and
[release procedure](docs/releasing.md).

## Try a development build

Each successful package job on a pull request provides a ZIP artifact
named for the Conda platform and Git revision. Choose the matching
platform from the [supported targets](docs/design.md#processor-architectures).
Extract the ZIP to an empty directory. Keep both the platform and
`noarch` subdirectories together.

Use the absolute path of that directory as a local channel. For example,

```sh
conda create -n gleiswerk-test --override-channels -c /path/to/extracted/channel -c conda-forge gleiswerk python=3.15
conda activate gleiswerk-test
python -I -c "import gleiswerk; print(gleiswerk.__version__, gleiswerk.__file__)"
```

This checks the installed Python package. Development builds are temporary
CI artifacts. See the [release procedure](docs/releasing.md) for publication.

See the [read-only S88 Python interface](docs/feedback.md) for simulated
examples and pending hardware checks.

## Open the example

With the environment active, run `gleiswerk` and choose **Open example**.
The A–B–C line opens disconnected with InterCity 101 in its roster.
No train is selected. Each section has unknown occupancy.

The application prints its local URL. Use it to reopen a closed tab
while the terminal is running. Use `gleiswerk --no-browser` to skip
opening the default browser. Stop the application with Ctrl+C.

Choose **Start simulation** to set all detectors free. Click each section
to toggle its detector independently. Try occupying A, B and C, then
clearing just B. Open the local URL in a second tab to watch changes.
**Stop simulation** returns every reading to unknown. These actions
never connect to the CS3+.

For a headless simulation, use the same Python model.

```python
from gleiswerk.railway import EXAMPLE, Railway

railway = Railway(EXAMPLE)
railway.start()
for index in (0, 1, 2, 1):
    railway.toggle(index)
assert railway.readings == [True, False, True]
railway.stop()
```

## Confirm a train

Select **InterCity 101** and choose **Confirm assignment** only if one
train accounts for every occupied section. Occupied sections must form
a single group. Leave the identity unknown if you cannot confirm it.
When feedback changes during confirmation, review the changed readings
before trying again. **Clear assignment** preserves all detector states.

The confirmed train stays on every occupied section. Try A → A+B → B
and reverse by occupying A again before clearing B. If the occupied
sections split or all detectors clear, tracking immediately suspends.
Check the actual readings, restore a single group and confirm again.

The event log below the layout shows the last 1,000 timestamped entries
in order. Look for a detector report, warning and tracking suspension
when B clears between occupied A and C. Refreshing preserves the log.
**Clear** empties the history without changing the train assignment.

If a tab loses its connection, it dims the last display, shows the last
update time and disables controls. The application keeps tracking.
The tab reconnects automatically and waits for a complete snapshot before
enabling controls. Check the log for changes during the interruption.

## Create a layout

Choose **New world** or use **Edit layout** while disconnected. Enter
a name and choose an open line or a closed loop. Add sections in track
order and give each a unique name and a positive whole length in
millimetres. Use **Up** and **Down** to move a section with its length.
Choose **Apply layout** to keep changes in memory or **Cancel** to
discard the form. A loop joins the last section to the first.

## Register a train and compare lengths

While disconnected, use **Edit roster** to add, change or remove trains.
Measure the complete coupled train end to end in whole millimetres.
Select a train to see spare length (+), equal measurements (0) or a
shortfall (−) in each section. Fit advice never stops tracking and does
not guarantee physical clearance. Each world has its own roster.

## Check optional wiring

Enter the CS3+ IP and any known S88 module and input pairs in the layout
editor. Leave both fields empty for an unwired section. Module 1 is nearest
the station. Inputs run from 1 to 16. The application lists missing
settings and allows simulation without wiring. This check is local and
cannot verify a physical connection.

## Launch a saved world

Run `gleiswerk "Basement railway.gleiswerk"` to open a standalone
[version 1 world](docs/design.md#world-file-format-version-1).
Invalid files produce a diagnostic containing the filename and affected
fields. A valid file opens disconnected with no train selected. The
running session uses its own in-memory copy.

In Python, `gleiswerk.files.read_world(path)` loads a `pathlib.Path`.
`gleiswerk.files.dumps_world(world)` produces indented JSON for the
configuration alone. It omits unconfigured wiring, assignments, detector
readings, connection status and event history.

## Save a world

**Save** opens a native file chooser the first time. Choose a filename
ending in `.gleiswerk`. **Save As** creates an independent copy and
makes it the destination for subsequent saves. The unsaved indicator
tracks configuration changes. Saving during simulation leaves the
assignment and detector readings in memory. If you cancel the chooser
or the write fails, the current file and edits stay active.

## Switch worlds

Choose **Open** to select a local file. The application validates the
entire file before asking about unsaved changes. An invalid file leaves
the current simulation running. **New** lets you prepare a blank layout
before switching. **Close** returns to the welcome screen.

If you have unsaved changes, **Cancel** keeps your current world,
**Discard** proceeds without writing, and **Save** proceeds only after
a successful write. This also applies to **Open example**. Each world
opens disconnected with its own layout, wiring and roster. No selection,
assignment, occupancy or event history carries over. Closing a browser
tab leaves the application and its active world running.
