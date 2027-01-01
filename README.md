# gleiswerk

gleiswerk is a project for following a train across a Märklin layout.
As the locomotive enters the next section, the operator should still see
the previous section occupied until the last detectable wagon clears it.

The [first milestone](docs/design.md#milestone-1--follow-one-train) covers
a terminal feedback monitor, a browser simulator, custom worlds and
read-only tracking through a CS3+. The operator drives the train.

The design is ready. Both commands, `gleiswerk-monitor` and `gleiswerk`,
are planned. Physical verification is pending.

See the [glossary](GLOSSARY.md), [design decisions](docs/adr/),
[contribution guide](.github/CONTRIBUTING.md) and
[release procedure](docs/releasing.md).
