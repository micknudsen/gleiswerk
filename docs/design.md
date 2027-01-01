# gleiswerk

## Project brief · 2026-12-21

gleiswerk will help an operator track individual trains on a Märklin H0
layout and eventually automate trains, turnouts and signals through a CS3+.
The first live tests will use a physical test layout. Other operators
should be able to install the software and try it on their own layouts.

Each milestone ends with a working demonstration that someone can run
and experiment with. A software demonstration can stand on its own.
Only the current milestone gets a detailed design. After testing it,
use the results to decide what to build next.

## Milestone 1 — follow one train

**Q1 accepted · 2026-12-21.** Completion requires a live demonstration
on a physical test track. Simulated feedback supports development and
automated tests. The full layout can still be under construction.

The operator registers a named train and its length, configures the track
sections and confirms the train's initial location. Selecting a train
shows how it fits in every section (Q51). The operator
drives with the CS3+ while gleiswerk follows live feedback and displays
the sections occupied by that train. See the [glossary](../GLOSSARY.md).

### Reference demonstration on the open line A–B–C

The three-section line describes the reference demonstration. Both runs
below are physical tests in WP4. The [test layout](#physical-test-layout)
will be designed around them. Q31 allows other section counts.

Use a train short enough to fit inside each section. Start with the train
entirely in A, confirm the assignment, then drive from A to C
and check that the display follows the same train through
**A → A+B → B → B+C → C**. In particular, entering B must not make
the train disappear from A while A still detects the last wagon.
Repeat the fit check with a train that exactly fits C and exceeds the
length of B. Verify the readings before moving the train and
check that tracking continues through B.

Automatic driving, braking, route planning, turnout control and signal
control are outside this milestone.

### Continuous occupancy detection

**Q2 accepted · 2026-12-22.** In live operation each track section has
its own S88 input for continuous occupancy detection. The simulator supplies the same
per-section changes. A momentary pulse on entry alone cannot tell us
whether a wagon remains in the previous section.

On the physical test track, place the last wagon by itself in each section
and check that the corresponding input stays active while the wagon is
stationary. Then stop the train across the A–B boundary with detectable
wheelsets on both sides and check that both inputs stay active.

The inputs report contact through wheelsets. They cannot identify a train
or establish the exact position of its rear buffer. These hardware checks
are pending.

Märklin describes [momentary and continuous contacts](https://static.maerklin.de/damcontent/7a/1e/7a1ea9a463d3afd0bc138b208e291dff1773224032.pdf#page=8)
and [wheelset detection on K track](https://static.maerklin.de/damcontent/39/ed/39edd7421aab46bad800327e21f8b51a1738043640.pdf#page=2).

### Train identity at startup

**Q3 revised · 2026-12-27.** When feedback starts, show each section reporting
occupancy as *occupied by an unknown train* until the operator explicitly
confirms a train assignment. This applies even when only one train is
registered. Opening a world starts with no train selected. Once the operator
selects and confirms a train, gleiswerk follows it using occupancy feedback.

To test this, save and close the world with InterCity 101 in A. Replace it with
another train in A and restart. The occupancy pattern is unchanged.
Check that InterCity 101 remains in the roster without being suggested
or selected and that the operator can assign the replacement train.

### Starting across section boundaries

**Q4 accepted · 2026-12-23.** Milestone 1 tracks one train at a time.
gleiswerk presents all occupied sections together. The operator confirms
that a single train occupies all of them in one assignment. This lets the
operator restart with a train across a boundary without moving it first.

Once every configured input has reported, offer an assignment only for
one nonempty group of consecutive occupied sections. The following cases
cover all startup patterns on the open line A–B–C.

| Occupied sections | Startup behaviour |
| --- | --- |
| None | No train to assign. Tracking stays inactive. |
| A, B or C alone | Offer the single section for confirmation. |
| A+B, B+C or A+B+C | Offer all occupied sections together for confirmation. |
| A+C with B clear | Block tracking. The occupied sections are disconnected. |

Consecutive occupied sections alone cannot establish that only one train
is present. If the operator cannot confirm the whole group, tracking stays
inactive. gleiswerk does not guess how to divide it among trains.

For example, one train spanning A+B and two separate trains in A and B
produce the same two occupied readings. In the second case, leave both
sections unassigned. The roster may contain many trains, but tracking
assumes a single train accounts for all occupancy on the monitored layout.

### Manual recovery from inconsistent occupancy

**Q5 accepted · 2026-12-23.** If the occupied sections become disconnected
during tracking, gleiswerk warns the operator and suspends the train
assignment. It keeps displaying live sensor readings without attributing
them to a train. The operator remains responsible for driving and stopping
the train with the CS3+.

Test recovery with simulated feedback on the open line A–B–C. On a
closed loop of three sections, A and C would be adjacent (Q32).

1. Confirm InterCity 101 across A+B+C.
2. Set B to clear. Check that the display shows A and C occupied, B clear
   and a warning that tracking is suspended. Block confirmation while the
   occupied sections remain disconnected.
3. Restore B. Check that all three sections show occupied and that the
   warning still indicates tracking is suspended pending confirmation.
4. Confirm the assignment again. Check that tracking resumes and the
   warning clears.

### Loss of the CS3+ connection

**Q6 accepted · 2026-12-23.** On detecting an unexpected loss of the
live connection, gleiswerk
warns the operator, suspends tracking, marks every section's occupancy as
unknown and attempts to reconnect automatically. Unknown occupancy must
never be treated as free.

After reconnection, repeat the startup checks. Wait for fresh readings
from every configured section before allowing confirmation. Even if the pattern
matches the last known location, the operator must confirm the assignment
again. The train could have moved while feedback was unavailable.

Test a simulated interruption with the train in A. Check that all three
sections become unknown. After reconnection, report A occupied and B free.
C must remain unknown and confirmation must stay unavailable. Report C
free and check that A is offered for confirmation. Tracking resumes only
after the operator confirms.

### Direction of travel

**Q7 accepted · 2026-12-23.** The operator can reverse at any point,
including while the train spans two sections. Keep the confirmed identity
as long as the feedback remains consistent with one train moving between
adjacent sections. Tracking requires no locomotive orientation, throttle
setting or intended destination.

Drive from A towards C, stop across B and C, then reverse back to A.
Check that **A → A+B → B → B+C → B → A+B → A** keeps the same train
assignment throughout, without another confirmation prompt.

### Loss of all occupancy during tracking

**Q8 accepted · 2026-12-23.** If all configured detectors report free while
tracking a train, apply the manual recovery procedure from Q5 immediately.
There is no grace period in Milestone 1. Keep displaying the live readings.
All sections are free according to the detectors. A connection loss
would instead make their occupancy unknown (Q6).

Simulate **B → all free → B** with a confirmed train in B. Check that the
assignment is suspended as soon as B clears. When B reports occupied again,
its occupant remains unidentified until the operator confirms the assignment,
even if the interruption was brief.

### Local browser interface

**Q9 accepted · 2026-12-25.** The operator observes the test track and
confirms assignments in a local browser interface. The running application
maintains the CS3+ connection, tracks the train and validates assignments
independently of the browser. The simulator can exercise the same railway
rules without opening a browser. See [ADR 0001](adr/0001-browser-interface.md).

One way to test this separation is to close the tab with a confirmed
train in A, simulate a move through A+B to B and reopen the tab. The same
train should appear in B. Losing the CS3+ connection during this test
would still require the recovery procedure from Q6.

### Programming language

**Q10 accepted · 2026-12-25.** Python is the primary language for gleiswerk.
Use Python for all railway logic, including tracking and future automation,
as well as simulation, CS3+ communication and the local web server.
Use HTML and CSS for the browser interface and keep JavaScript confined
to that interface.

### Distribution

**Q11 accepted · 2026-12-25.** Distribute gleiswerk as one Conda package
with the railway logic, CS3+ support, feedback monitor (Q62), simulator,
local web server, browser interface and example worlds. Keep these
components separate internally and release them together on the
`micknudsen` Conda channel (Q72).

To check the package, install it in a fresh Conda environment outside the
source checkout. Run `gleiswerk`, open the bundled A–B–C example and follow
a simulated train in the browser without a CS3+, a separately installed
web server or JavaScript development tools.

### Operating systems and validation

**Q12 accepted · 2026-12-25.** Support macOS, Linux and Windows from
Milestone 1. On each operating system, use GitHub Actions to run the
software tests, install the Conda package in a fresh environment and
exercise the installed simulator.

Validate live tracking first on macOS with a physical CS3+. Document
physical results separately for each platform. Until a physical test
passes, label CS3+ operation on that platform as unverified, even when
all automated checks pass.

### Processor architectures

**Q13 accepted · 2026-12-25.** Run the automated checks from Q12 on
these five targets. Verify that the selected dependencies install on each
target before claiming support. Windows ARM64 is deferred.

| Operating system | Architecture | Conda platform |
| --- | --- | --- |
| macOS | Apple silicon | `osx-arm64` |
| macOS | Intel | `osx-64` |
| Linux | x86-64 | `linux-64` |
| Linux | ARM64 | `linux-aarch64` |
| Windows | x86-64 | `win-64` |

### Python support policy

**Q14 accepted · 2026-12-25.** Support only the latest stable CPython
minor series, currently 3.15.x. Allow patch updates within that series.
When the next stable minor arrives, replace the previous target. Keep the
Python package metadata, Conda recipe and CI matrix aligned.

Document installation in a dedicated Conda environment. Test the single
supported Python series on all five targets from Q13. See
[ADR 0002](adr/0002-python-support.md) for the trade-off.

### Static type checking

**Q15 accepted · 2026-12-25.** Strict static type checking is a required
CI check for all project Python code. This includes the railway logic,
simulator, CS3+ communication, web API, tests and development scripts.
Every exception requires an explicit justification.

**Q16 accepted · 2026-12-25.** Use mypy in strict mode as the single
required Python type checker. Local development and CI share the same
configuration in `pyproject.toml`. The initial settings are

```toml
[tool.mypy]
python_version = "3.15"
strict = true
warn_unreachable = true
show_error_codes = true
```

### Python linting and formatting

**Q17 accepted · 2026-12-25.** Use Ruff for Python linting, import sorting
and formatting. Configure it in `pyproject.toml`. CI requires both
`ruff check .` and `ruff format --check .` to pass without modifying
files. Developers can run `ruff check --fix .` followed by `ruff format .`
to apply fixes locally.

**Q18 accepted · 2026-12-25.** Use an explicit selection of stable Ruff
rules. Every exception requires an explicit justification. The settings
below include the documentation and complexity checks from Q19–Q21.
The test and fixture exemptions from Q19 still need to be applied when
the test layout is defined.

```toml
[tool.ruff]
target-version = "py315"

[tool.ruff.lint]
select = [
    "E4", "E7", "E9",
    "F",
    "I",
    "B",
    "UP",
    "SIM",
    "C4",
    "RUF",
    "D", "D401",
    "C901",
]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.mccabe]
max-complexity = 10
```

### Documentation

**Q19 accepted · 2026-12-25.** Require docstrings for packages and all
public modules, classes, methods and functions. Use Ruff in CI to check
their presence. Docstrings are optional for private helpers, test functions
and test fixtures.

Explain behaviour, assumptions, constraints and relevant railway concepts.
Avoid repeating types already given in the annotations.

**Q20 accepted · 2026-12-25.** Use English throughout the codebase and
documentation. Write Google-style Python docstrings. Begin function and
method docstrings with a concise imperative sentence. Use `Args`, `Returns`
and `Raises` where applicable. Document relevant exceptions and include
examples when they clarify complex behaviour.

Extend the Q18 selection with Ruff's `D` rules and explicitly enable
`D401` for imperative wording. The [Google preset](https://docs.astral.sh/ruff/settings/#lint_pydocstyle_convention)
omits that check. Preserve the Q19 exemptions for tests and fixtures.
Reviewers check the accuracy of the documentation, including the exception
descriptions and examples.

### Code complexity

**Q21 accepted · 2026-12-25.** Limit cyclomatic complexity to 10 per
Python function or method. Enforce this in CI with Ruff's `C901` rule.
Any exception requires an explicit justification.

### Automated testing

**Q22 accepted · 2026-12-25.** Use pytest as the standard framework for
automated Python tests. Apply the same strict mypy and Ruff checks to
tests as to production code, with the Q19 docstring exemptions for test
functions and fixtures.

The eight startup occupancy patterns in Q4 provide a parameterised test
case. Check both whether assignment is available and which sections the
operator can confirm together.

**Q23 accepted · 2026-12-26.** CI requires 100% statement coverage and
100% branch coverage of the railway model, train assignment, tracking,
recovery rules and length calculations. Every coverage exclusion requires
an explicit justification.

Test boundary conditions even when they exercise an already covered
branch. For example, compare trains shorter than, equal to and longer
than the section length.

### Testing CS3+ communication

**Q24 accepted · 2026-12-26.** Exercise the production CS3+ communication
code in CI with a minimal test double. The railway simulator supplies
section occupancy changes. The test double supplies scripted CS3+ messages
and connection failures so tests also exercise how gleiswerk interprets
incoming data. Limit the double to behaviour needed for Milestone 1.

Cover connection, occupancy reports, duplicate and malformed messages,
unexpected messages, loss of connection and retrieval of fresh readings
after reconnection. For example, use the test double to exercise the
partial readings scenario in Q6 through the production communication code.
The physical demonstration with a real CS3+ remains mandatory.

**Q25 accepted · 2026-12-26.** CI requires 100% statement coverage and
100% branch coverage of CS3+ message encoding, decoding and validation,
connection state management and reconnection decisions. Every coverage
exclusion requires an explicit justification.

Test actual network I/O through mandatory scenario-based integration tests.
Keep this boundary narrow. For example, an integration test exercises a
connection interruption. The decision to suspend tracking and request
fresh readings remains subject to full coverage.

### Testing the web API

**Q26 accepted · 2026-12-26.** CI requires 100% statement coverage and
100% branch coverage of gleiswerk's Python web API code. Third-party
framework internals are outside this scope.

Exercise successful requests, invalid requests and error responses through
API integration tests. For example, check that a valid assignment succeeds
and that an unknown train, an empty track, disconnected occupied sections
or a lost CS3+ connection each prevent assignment.

### Testing the browser interface

**Q27 accepted · 2026-12-26.** CI must run end-to-end tests of essential
operator workflows in a real browser against the installed application
in simulation mode. Milestone 1 has no JavaScript coverage threshold.

- Open the example world, start simulation, confirm a train assignment
  and verify that the train's identity appears.
- Simulate movement and check that occupied sections update without a
  manual refresh. Refresh the page and verify that tracking persists.
- Simulate disconnected occupied sections and check the warning from Q5.
- Simulate loss of the CS3+ connection, check that all sections become
  unknown and verify that reconnection requires confirmation under Q6.

**Q28 accepted · 2026-12-26.** Write end-to-end browser tests in Python
using Playwright and its official `pytest-playwright` plugin. Keep the
test tools and their browser binaries out of the application package.
Verify that the plugin can launch a browser and run a test under Python
3.15 during implementation.

### Browser test matrix

**Q29 accepted · 2026-12-26.** Run the full Q27 suite on Chrome Stable
and Playwright Firefox on all three platforms below, plus Playwright
WebKit on Apple silicon macOS.

**Q30 accepted · 2026-12-26.** Include Microsoft Edge Stable on Windows
x86-64, bringing the total to eight browser combinations. Python, package
installation and simulator checks continue on all five targets from Q13.

| Platform | Chrome Stable | Playwright Firefox | Playwright WebKit | Edge Stable |
| --- | --- | --- | --- | --- |
| macOS Apple silicon | Yes | Yes | Yes | — |
| Linux x86-64 | Yes | Yes | — | — |
| Windows x86-64 | Yes | Yes | — | Yes |

[Playwright browser differences](https://playwright.dev/python/docs/browsers)
matter when reporting results. Playwright can launch Google Chrome Stable
and Microsoft Edge Stable directly. Its patched Firefox and WebKit builds do not verify the exact
Firefox and Safari applications installed by users.

### Configurable track sections

**Q31 accepted · 2026-12-26.** Support an arbitrary number of consecutive
track sections. The operator configures each section's name, length
and optional S88 address (Q60). Track order determines adjacency independently of section
names or input numbers.

Test a longer line A–B–C–D–E with S88 addresses 1:5, 1:12, 2:8, 1:2
and 2:9 respectively.
Follow the train through C → C+D → D → D+E → E. Check that C+E with D
clear suspends tracking. After reconnecting, withhold E's reading to check
that confirmation waits for every section.

### Open lines and closed loops

**Q32 accepted · 2026-12-26.** Support one open line or one closed loop.
On a loop, the last and first sections are adjacent. Apply this rule both
when confirming the initial assignment and when tracking in either direction.
Loops allow repeated laps during physical testing.

Use the same sequence A–B–C–D–E–F to test both configurations.

- At startup, offer F+A+B as one assignment on the loop. Block that
  assignment on the open line.
- On the loop, follow F → F+A → A and reverse through A → A+F → F.
  Keep the same train identity throughout.
- A+D alone is disconnected in both configurations. Apply the same
  recovery rule as in Q5 if this occurs during tracking.

### Layout configuration

**Q33 accepted · 2026-12-26.** Provide a browser form where the operator
names the layout, chooses an open line or closed loop and edits an ordered
list of sections. Each row contains the section name, length in
millimetres and optional S88 module and input fields. The operator can
add, remove and reorder rows, then save or cancel without editing a file.

Test the form by reordering an open line from A–B–C to A–C–B. After saving,
A and C must be adjacent. Check that each section retains its own length
and S88 address. Repeat the edit and cancel to verify the saved order remains
unchanged.

### Self-contained worlds

**Q34 accepted · 2026-12-26.** Operators can save multiple named worlds
locally. Each contains one layout. Only one world is active at a time.

**Q35 revised · 2026-12-26.** Each world owns all its railway data,
including its layout, S88 mappings, connection settings, train roster
and assignments. This replaces the shared-roster decision. An operator
using the same physical train in two worlds registers it independently in
each. See [ADR 0003](adr/0003-self-contained-worlds.md).

Test isolation with two saved worlds.

1. In a three-section test world, register InterCity 101 and assign it to A.
2. Open a new eight-section loop world. Even if it also uses section A
   and the same S88 input, verify that it has no InterCity 101 registration
   or active assignment.
3. Register InterCity 101 separately in the loop world. Change its length
   and reorder the sections there. Save and restart gleiswerk.
4. Open each world and verify its own train length, section order, topology
   and feedback mappings. Deleting a train in one world leaves the other
   world's registration intact.

### World files

**Q36 accepted · 2026-12-27.** Store each world in one standalone file.
Only one world can be open at a time. The operator can create, open and
save worlds, and use *Save As* to create an independent copy. Copying the
file is sufficient for backup or sharing. Opening it requires no separate
catalogue, database or import step.

Test *Save As* by copying a world, changing a train length in the copy
and saving it. Verify the original retains its previous value. Open the
copy alone in a fresh installation and verify that the layout, roster and
settings are available. The copy opens without a selected train and
requires a new assignment under Q3.

**Q37 accepted · 2026-12-27.** Save each world as human-readable,
indented JSON with an explicit format version independent of the gleiswerk
release. Parse the file when opening the world. Process live feedback
using the active world's internal representation and serialize the world
to JSON when saving. Q71 defines the version 1 structure.
See [ADR 0004](adr/0004-world-file-format.md).

Test that simulated occupancy changes and train tracking continue after
the initial load without reading the world file again.

### Active world in memory

**Q38 accepted · 2026-12-27.** Keep the active world in memory as typed
Python objects. Build lookup tables from the active world's configuration
so incoming S88 feedback can be matched directly to a track section.
Milestone 1 needs no SQLite database.

Test with two worlds that map the same S88 input to different sections.
After opening the second world, verify that a new report for that input
updates only the section in the second world.

### Saved configuration and live state

**Q39 revised · 2026-12-27.** Save the world name, layout topology,
sections, section lengths, S88 mappings, CS3+ connection settings and train
roster. The file contains no record of which train was last tracked.
Keep train selection, locations, confirmed assignments, occupancy readings,
connection status and tracking status in memory only.

Save with InterCity 101 across A+B, close the world and move the train
to D. Reopen the world. Check that the file contains no live state and
that only fresh feedback determines which sections appear occupied.
D should appear occupied by an unknown train until the operator selects
and confirms a train.

### Explicit saving

**Q40 accepted · 2026-12-27.** Write world files only when the operator
chooses *Save* or *Save As*. Show a visible indication of unsaved changes.
Ordinary train movements never trigger that indication.

When *New*, *Open* or *Close* would discard unsaved changes, offer
*Cancel*, *Discard* and *Save*. Cancel keeps the current world and its
edits. Discard proceeds without writing the edits. Save proceeds only
after a successful write. Closing a browser tab leaves the world open
in the running application (Q9).

**Q41 resolved · 2026-12-27.** Switching between registered trains alone
leaves the world unmodified. Verify that switching trains causes no save
prompt and that explicitly saving before and after the switch produces
the same world data.

**Q42 accepted · 2026-12-27.** Use the `.gleiswerk` extension for world
files, for example `basement.gleiswerk`. The contents are the versioned,
indented JSON described in Q37.

### World file validation

**Q43 accepted · 2026-12-28.** Validate the candidate file before offering
to discard edits or replacing the active world. Reject invalid JSON,
unsupported format versions, missing required properties and invalid
railway data. Never correct a file automatically or load part of it.
Report all errors that can be identified together, naming the file and
the affected fields or sections.

Test with an unsaved edit in the active world. Try to open a second file
where A and C both use S88 address 2:8 and B has a negative length.
Check that both errors appear together and that the active world, its
unsaved edit and its tracking session remain intact. Repeat with malformed
JSON and an unsupported format version. Only after validation succeeds
does the unsaved-changes procedure from Q40 apply.

### Local file selection

**Q44 accepted · 2026-12-28.** For Milestone 1, the browser and gleiswerk
run on the same computer. Python opens a native desktop file chooser for
*Open* and *Save As*. The operator can choose any accessible directory.
*Save* writes to the current file, prompting for a location on the first
save of a new world. Remote operation is deferred.

Check that cancelling a chooser preserves the active world, its file path
and any unsaved edits. After a successful *Save As*, verify that the next
*Save* updates the copy and leaves the original intact. Browser tests can
exercise the application's response to a selection or cancellation using
a simulated chooser. Check the actual desktop dialog separately.

### Launching gleiswerk

**Q45 accepted · 2026-12-29.** The `gleiswerk` command opens the browser
and accepts one optional positional argument, the path to a world file.

- `gleiswerk` displays a welcome screen with options to create a world,
  open an existing world or explore a bundled example.
- `gleiswerk basement.gleiswerk` opens the specified world directly,
  applying the same validation as the browser's *Open* action (Q43).

Test both launch paths from a fresh installation. Verify that opening
the same invalid file from the command line and through *Open* reports
the same validation problems.

### Operating modes

**Q46 accepted · 2026-12-29.** Every world opens in *Disconnected* mode,
including bundled examples and worlds opened from the command line.
The operator can edit the world without feedback. All sections have
unknown occupancy until readings arrive. The operating mode is never
saved in the world file.

- *Start simulation* uses simulated feedback without contacting the CS3+.
- *Connect to CS3+* starts live operation using the physical layout.

Automatic reconnection under Q6 applies only to unexpected connection
loss during live operation. An intentional disconnect leaves the world
disconnected. Refreshing the browser tab leaves the current session
running (Q9).

Test by reopening a world that has valid connection settings. Verify
that opening it and starting simulation both leave the CS3+ untouched.
In a separate live session, disconnect intentionally and verify that
gleiswerk makes no attempt to reconnect.

### Editing during operation

**Q47 accepted · 2026-12-29.** Only Disconnected mode permits configuration
changes. Stop simulation or disconnect intentionally before editing. An
unexpected connection loss leaves live recovery in progress under Q6.

| Action | Disconnected | Simulation | Live |
| --- | --- | --- | --- |
| Edit the layout, train roster or connection settings | Yes | No | No |
| Inspect configuration or save the world | Yes | Yes | Yes |
| Assign or track a train with valid feedback | No | Yes | Yes |

Test that the browser and API both enforce the editing restrictions.
Verify that saving during operation omits live state (Q39) and that
editing becomes available again on return to Disconnected mode.

### Manual sensor simulation

**Q48 accepted · 2026-12-29.** In Simulation mode, clicking a section
toggles its detector between occupied and free. Each change enters the
same tracking logic as live occupancy feedback. The operator controls
the detectors independently, even when the resulting pattern is
inconsistent. The tracker decides how to respond. The simulator does
not calculate train motion, speed or position.

On the open line A–B–C, confirm a train across A+B+C. Click B to clear
it. Verify that A and C remain occupied and tracking is suspended.
Click B again and check that all three sections show occupied while
tracking awaits confirmation (Q5). Verify that manual sensor controls
are unavailable in Live and Disconnected modes.

### Live event log

**Q49 accepted · 2026-12-29.** Show a timestamped event log below the
layout in Simulation and Live modes. Keep the log in memory for the active
world only. Saving a world never writes the log to its file.

| Category | Events |
| --- | --- |
| `CONNECTION` | Connections, disconnections and reconnections |
| `SENSOR` | Occupancy feedback from a physical or simulated detector |
| `OPERATOR` | Manual assignments and interventions |
| `TRACKING` | Changes in train location or tracking status |
| `WARNING` | Inconsistencies requiring attention |
| `ERROR` | Operational failures |

Repeat the Q48 test on the open line. Check that the log shows the
`SENSOR` report for B clearing, the `WARNING` about disconnected occupancy
in A and C, and the `TRACKING` event for suspension. After B becomes
occupied again, verify that the operator's confirmation precedes resumption.
Opening another world must never expose entries from the previous world.

**Q50 accepted · 2026-12-29.** Retain the latest 1,000 entries. At capacity,
each new entry replaces the oldest. The operator can clear the log with
*Clear*. Refreshing the browser preserves the log and closing the world
discards it. The capacity is fixed for Milestone 1.

Generate 1,001 numbered entries in an empty log. After a browser refresh,
verify that entries 2 through 1,001 remain in order. Clear the log and
verify that a refresh leaves it empty. Generate a new entry, close and
reopen the world, and verify that the entry is gone.

### Train fit by section

**Q51 accepted · 2026-12-29.** Selecting a train automatically displays
the fit for every section on the layout without requiring a destination.
Subtract the train length from each section's physical length. Display
the result in millimetres. A positive value gives the spare length, zero
means the entered lengths match and a negative value shows the shortfall.
The comparison is advisory. A train can pass through a shorter section
and tracking continues.

Select a train measured at 1,250 mm on an open line with lengths of 1,500 mm
in A, 900 mm in B and 1,250 mm in C. Expect +250 mm, −350 mm and 0 mm
respectively. Simulate A → A+B → A+B+C → B+C → C and check that the
assignment stays active throughout.

### Section boundaries near turnouts

**Q52 accepted · 2026-12-29.** Every section has a single length in
millimetres, measured along the track between its boundaries. Use that
length directly for the fit calculation on every layout. There are no
separate clearance fields or deductions in Milestone 1.

**Future layout example · clarified 2027-01-01.** The permanent layout
will have feedback on all track sections except the turnouts themselves.
In one particular arrangement between two turnouts, short sections A and
C flank a longer section B. Each has independent feedback. Occupancy of
either short section indicates that a vehicle is near the corresponding
turnout. The boundaries of B already define the intended stopping space,
so its full physical length is usable. Subtracting A and C from B would
count the clearance twice.

Test with a train shorter than B. It fits in B even when stopped across
A+B. Show both occupied sections in that position. The fit calculation
describes capacity, while the sensors indicate where wheelsets are detected.
As described in Q2, the outermost wheelset and buffer can be in different
sections. Turnout control remains outside Milestone 1.

### Train registration

**Q53 accepted · 2026-12-29.** Register each train as a complete unit
in the active world's roster. The operator enters a name and the measured
end-to-end length in millimetres with all vehicles coupled. A locomotive
running alone uses its own length. If the composition changes, the operator
remeasures the train and updates the length in Disconnected mode.
Individual vehicle registration and automatic length calculations are
deferred.

Register InterCity 101 at 1,250 mm and verify that it exactly fits a
1,250 mm section. Change its measured length to 1,400 mm and check that
the same section now shows a 150 mm shortfall.

### Naming trains and track sections

**Q54 accepted · 2026-12-29.** Train names must be nonempty and unique
within each world's roster. Ignore surrounding whitespace and case when
checking uniqueness. Preserve capitalisation for display. Allow Unicode
characters, spaces and punctuation. Apply these rules when registering
or renaming a train and when validating a world file.

With `InterCity 101` already registered, reject `intercity 101`, the same
name with surrounding spaces and any whitespace-only name. Accept
`InterCity 102`, `Øresundstog` and `München–Hamburg`. A separate world
can have its own `InterCity 101`.

**Q55 accepted · 2026-12-29.** Apply the same naming rules to track
sections when creating or editing a layout and when validating a world
file. Check section names against other sections in that world only.

With a section named `Nordkurve`, reject a second section named
`nordkurve` even with surrounding spaces. Accept a train named
`Nordkurve` in the same world and a section named `Nordkurve` in another.

### Measurement precision

**Q56 accepted · 2026-12-30.** Use positive whole millimetres for train
and section lengths in the browser, world files and internal calculations.
Measure the coupled train end to end and the assembled section along the
track between its boundaries. Reject zero, negative and fractional lengths
without silently rounding them. Fit differences can be zero or negative.

Märklin specifies fractional lengths even for fixed straight K-track
pieces, including [2204 at 22.5 mm](https://www.marklin.com/products/details/article/2204)
and [2208 at 35.1 mm](https://www.marklin.com/products/details/article/2208).
Catalogue dimensions alone do not establish the precision of the installed
section. A displayed difference of 0 mm gives no guarantee of clearance.

### CS3+ connection settings

**Q57 accepted · 2026-12-30.** The operator can enter the CS3+ IP address
manually in each world's connection settings. Require the address only
when connecting to the CS3+. Automatic discovery is deferred.

Create, save and reopen a world without an address. Verify that simulation
works and that choosing *Connect to CS3+* prompts for the missing address
before attempting a connection. With an address saved, opening the world
still leaves it disconnected (Q46).

### Physical feedback hardware

**Q58 accepted · 2026-12-30.** Target one chain of Märklin S88 AC
modules (60881) connected directly to the CS3+ (60216). Defer Link S88
and multiple buses. Keep the hardware-specific addressing separate from
the tracking rules.

The [CS3+ manual](https://static.maerklin.de/damcontent/c1/ce/c1ce554ad6ad195c04e32ba1b4dd64511764068661.pdf#page=3)
describes the direct connection. Each [60881 module](https://static.maerklin.de/damcontent/7a/1e/7a1ea9a463d3afd0bc138b208e291dff1773224032.pdf#page=32)
has inputs 1–16. Verify the mapping from physical inputs to feedback
messages on the actual CS3+ during hardware testing.

**Q59 accepted · 2026-12-30.** Identify each S88 input by the pair
`module:input`. Module 1 is nearest the CS3+. Number subsequent modules
in chain order. Input numbers run from 1 to 16 on each module. This is
the operator's wiring reference, independent of the network encoding.

Validate the complete pair within a world. Accept 1:1, 1:16 and 2:1 on
different sections. Reject a repeated 2:1, module 0 and inputs 0 or 17.

**Q60 accepted · 2026-12-30.** A section may have no S88 address. Allow
operators to save, reopen and simulate partially or entirely unwired
layouts. A supplied address must still be a complete, valid and unique
pair under Q59. The simulator targets sections directly.

Before attempting a live connection, check the CS3+ address (Q57) and
all section mappings. If any mappings are missing, stay disconnected
and list every affected section.

Test a world with a CS3+ address, A at 1:1, B at 1:2 and C and D unmapped.
Save and reopen it, simulate movement through C and D, then stop simulation.
Verify that *Connect to CS3+* identifies both missing addresses without
contacting the command station.

### First hardware work package — read-only feedback monitor

**Q61 accepted · 2026-12-30.** Build a standalone terminal monitor before
integrating CS3+ feedback into the browser application. Reuse its
communication code in gleiswerk. The monitor may request feedback but
must never issue commands to operate trains, turnouts or signals.
Software-only work can proceed independently.

Verify the following on the physical test track.

1. Connect with a wagon already stationary on one section. Check that the
   monitor reports the occupied and free inputs without requiring movement.
   Keep any input with no confirmed reading unknown.
2. Activate each detector individually. Compare its physical module and
   input number with the monitor's output.
3. Drive manually across a section boundary. Verify that timestamped
   changes show both inputs occupied before the first clears.
4. Interrupt the network connection, change occupancy while disconnected
   and restore the connection. Verify that the monitor reports the outage,
   reconnects and obtains fresh readings without further movement.

These hardware checks are pending. Record any gaps in initial readings,
address mapping or recovery before relying on them for live tracking.

**Q62 accepted · 2026-12-30.** Include a separate `gleiswerk-monitor`
command in the gleiswerk Conda package. It accepts a CS3+ IP address and
one or more S88 addresses in `module:input` form. It runs in the terminal
without a world file, browser, layout or train registration.

```sh
gleiswerk-monitor 192.168.1.100 1:1 1:2 1:3
gleiswerk-monitor 192.168.1.100 1:16 2:1 2:2
```

Exercise the second example against the test double to verify that the
last input of one module and the first input of the next are distinct.

### Initial readings and live feedback

**Q63 accepted · 2026-12-30.** Test the following strategy in the monitor
and reuse it for live tracking if the CS3+ hardware checks pass.

1. On connection or reconnection, mark monitored inputs unknown and
   start listening for changes before requesting their current states.
2. Request the current state of every monitored input. Process incoming
   changes throughout initialisation. Keep unconfirmed inputs unknown.
3. Use change notifications for normal operation. Under Q4 and Q6,
   assignment requires fresh readings for every configured section.

The [CS2 CAN protocol v2.0, page 40](https://streaming.maerklin.de/public-media/cs2/cs2CAN-Protokoll-2_0.pdf#page=40)
describes current-state queries and change notifications for S88 inputs.
CS3+ behaviour remains unverified. In addition to the Q61 checks,
change one detector while another input is still awaiting its first
reading. Compare the final display with the physical detector states.

### Confirming an assignment against current occupancy

**Q64 accepted · 2026-12-30.** At startup, during recovery and for manual
assignments, reject a pending confirmation if occupancy changed since
the operator reviewed it. Check this in the running application when it
receives the confirmation. Show the previous and current readings. If
the new pattern is valid, keep the selected train available and require
fresh confirmation. Otherwise block assignment under Q4 and Q6.

Test by selecting InterCity 101 for A+B and clearing A before the API
receives the confirmation. Verify that the original request fails and
that B remains occupied by an unknown train until the operator explicitly
confirms B. Repeat with A+B+C changing to A+C on the open line and check
that confirmation is unavailable.

### Clearing a train assignment

**Q65 accepted · 2026-12-30.** In Live and Simulation modes, *Clear
assignment* stops tracking and removes the train identity from every
occupied section. Keep receiving feedback without disconnecting or
changing any detector reading. Log the action as an operator event.
The saved world and its roster remain unchanged.

With A+B occupied, clear a mistaken assignment. Verify that both sections
still show occupied with unknown identity. If one registered train
accounts for both sections, confirm it using the current readings (Q64)
and verify that tracking resumes without reconnecting.

### Work packages

**Q66 accepted · 2026-12-30.** Each work package delivers something the
operator can install and run. WP1 and WP2 can proceed independently.
WP3 builds on WP2. WP4 brings together WP1 and WP3, so only WP1 and WP4
require physical hardware for acceptance.

| Package | What the operator can try |
| --- | --- |
| 1. Feedback monitor | Run `gleiswerk-monitor` and check stationary inputs, changes and reconnection on the CS3+ (Q61–Q63). |
| 2. Browser simulation | Open the bundled A–B–C world, assign one train, toggle detectors and recover from a tracking error using the event log. |
| 3. Custom worlds | Build a line or loop, register trains, check fit, save and reopen the world, then run it in simulation. |
| 4. Live tracking | Connect the browser application to the CS3+ through the feedback code verified in WP1. Drive manually on the physical test layout and verify the A–B–C demonstration from Q1. |

Use the agreed packaging and CI checks as each component arrives.
The physical demonstration in package 4 remains the milestone acceptance
test. Track the [physical checks](#physical-acceptance-issues) separately
from software delivery.

### Local web application

**Q67 accepted · 2026-12-30.** Use [FastAPI](https://fastapi.tiangolo.com/)
for the web API and [Uvicorn](https://uvicorn.dev/) as the local server
from WP2 onward. Include both as Conda dependencies. The `gleiswerk`
command starts the server on the loopback interface (`127.0.0.1`).
Keep railway logic independent of both components as specified in
[ADR 0001](adr/0001-browser-interface.md).

**Q68 accepted · 2026-12-31.** Build the Milestone 1 interface with plain
HTML, CSS and small, independent JavaScript modules. Ship the files directly
in the Conda package without a frontend framework or a JavaScript build
step. Keep railway decisions in Python. The Playwright tests from Q27–Q30
exercise the interface shipped in the installed package.

### Browser communication

**Q69 accepted · 2026-12-31.** Send operator actions such as saving a
world or confirming an assignment to the Python application as HTTP
requests. On each WebSocket connection, including reconnections, the
application sends the browser its complete current state. It then pushes
updates for occupancy, train locations, connection status, events and
warnings as they occur.

Test by interrupting only the browser's WebSocket while the application
continues tracking a confirmed train. Move the train from A to B during
the interruption. On reconnection, check that the browser shows B and
the intervening log entries without requiring a new sensor event or
assignment. If the CS3+ connection also failed, the state shown must
reflect Q6 recovery.

**Q70 accepted · 2026-12-31.** When the browser loses its WebSocket
connection, dim the last display, show a warning with the last update
time and disable controls. Reconnect automatically. Keep the warning
visible and controls disabled until the complete current state arrives.
Then restore the controls permitted by the current mode. A browser outage
alone leaves tracking and the CS3+ connection undisturbed.

Test the interval between WebSocket reconnection and the arrival of the
current state. Verify that controls remain disabled throughout that gap.

### World file format version 1

**Q71 accepted · 2026-12-31.** Use the following JSON structure.
One name identifies the world and its sole layout. Section order defines
connectivity. Use `open_line` or `closed_loop` for topology. Omit
`cs3_ip` and individual `s88` fields when unconfigured.

The sample lengths below illustrate the turnout example in Q52.

```json
{
  "format_version": 1,
  "name": "Basement railway",
  "cs3_ip": "192.168.1.100",
  "layout": {
    "topology": "open_line",
    "sections": [
      {"name": "A", "length_mm": 180, "s88": {"module": 1, "input": 1}},
      {"name": "B", "length_mm": 1500, "s88": {"module": 1, "input": 2}},
      {"name": "C", "length_mm": 180, "s88": {"module": 1, "input": 3}}
    ]
  },
  "trains": [
    {"name": "InterCity 101", "length_mm": 1250},
    {"name": "Freight 204", "length_mm": 1700}
  ]
}
```

### Development and releases

**Q72 revised · 2026-12-31.** Build installable Conda packages in this
repository and publish gleiswerk releases to the `micknudsen` channel.
Each work package must be installable for testing. A public release is
a separate decision.

Use focused GitHub issues and pull requests with automated checks.
See the [development instructions](../AGENTS.md) and use the repository's
[`gleiswerk-release` skill](../.agents/skills/gleiswerk-release/SKILL.md)
for the [release procedure](releasing.md).

### Protected master

**Agreed · 2026-12-31.** Protect `master` from the first pull request.
Every change, including documentation, dependency updates and releases,
goes through a pull request. The same rules apply to maintainers,
administrators and automation. Block direct pushes, force pushes and
deletion of `master`. Allow no bypasses.

Require the branch to be up to date with `master` and all required CI
checks to pass on the current revision. Reviewer approval is optional so
a sole maintainer can merge their own work. Allow only squash merges and
require linear history. Each pull request adds one commit to `master`.
Enable automatic deletion of the merged source branch on GitHub.
This leaves `master` and local working branches intact.

The [contribution guide](../.github/CONTRIBUTING.md) describes how to
enforce these rules on GitHub, including the first CI run.

### Automated issue delivery

**Q73 accepted · 2026-12-31.** Use the repository's
[`fix-issues` skill](../.agents/skills/fix-issues/SKILL.md) to work through
GitHub issues marked `ready-for-agent`. Select the requested issues at the
start of a run and handle them one at a time in dependency order.

Each issue gets a focused branch, tests, relevant documentation and one
pull request. Repair CI failures on that branch. Verify the protected
squash merge and issue closure before moving on. Leave blocked issues
open and continue only with independent work. GitHub handles deletion of
merged branches.

### Physical acceptance issues

**Q74 accepted · 2027-01-01.** Track checks that require the physical
layout in separate GitHub issues labelled `ready-for-human`. Keep the
corresponding software issues labelled `ready-for-agent`. A pull request
can close the software issue when its tests pass and it merges. Reference
the physical checks without closing them.

| Work package | What the operator verifies on the layout |
| --- | --- |
| WP1 · Feedback monitor | Check stationary occupancy, S88 input mapping, changes during initial readings, boundary crossings and fresh readings after reconnecting (Q2, Q61, Q63). |
| WP4 · Live tracking | Drive both trains through A–B–C in separate runs. Check that the browser keeps the assignment across section boundaries and through a section shorter than the train (Q1, Q66, Q75). |

Record the tested build, platform and observations in each physical issue.
Leave failed or untested checks open until the operator verifies them.
WP1 and WP4 each require their own physical checks to pass. WP2 and WP3
can proceed while WP1 awaits testing. Milestone 1 still requires the live
demonstration in WP4.

### Physical test layout

**Q75 accepted · 2027-01-01.** Plan and build the test layout separately
before the WP1 hardware checks. Use the WP1 feedback tests and both WP4
runs to choose the track arrangement, section lengths and detector
boundaries. Track pieces and dimensions remain open.

- **WP1.** Give A, B and C independent S88 inputs. Allow a wagon to
  stand in each section and a train to straddle a boundary while both
  detectors report occupancy (Q2, Q61–Q63).
- **WP4, first run.** The short train must fit entirely inside each
  section so the operator can demonstrate A → A+B → B → B+C → C.
- **WP4, second run.** Choose a longer train and size C to match its
  measured length in whole millimetres. Make B shorter than that train.
  Verify that gleiswerk displays 0 mm for C and a shortfall for B while
  tracking continues through B (Q51, Q56).

The short sections near turnouts in Q52 belong to the future permanent
layout. They impose no constraints on the test layout.

### Design sign-off

**Q76 accepted · 2027-01-01.** The Milestone 1 design round is complete.
Use the [four work packages](#work-packages) to plan implementation.
Acceptance of the milestone still requires the live demonstration in WP4.

## Later possibilities

These are examples of working demonstrations. Their order and scope are open.

- **Controlled stop** — Send one train to a selected section and stop it there.
- **Junction operation** — Set a turnout and signal for a selected path and run a train through it.
- **Shared track** — Run two trains that take turns using the same stretch of track.
