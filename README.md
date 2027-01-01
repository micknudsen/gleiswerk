# gleiswerk

gleiswerk is a project for following a train across a Märklin layout.
As the locomotive enters the next section, the operator should still see
the previous section occupied until the last detectable wagon clears it.

The [first milestone](docs/design.md#milestone-1--follow-one-train) covers
a terminal feedback monitor, a browser simulator, custom worlds and
read-only tracking through a CS3+. The operator drives the train.

The [terminal monitor](docs/feedback.md#terminal-monitor) is available in
development builds. The browser command `gleiswerk` is planned.
Physical verification is pending.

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
