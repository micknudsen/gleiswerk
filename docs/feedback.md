# Direct S88 feedback

Use one chain of 60881 modules connected directly to the CS3+ (60216).
Count modules from 1 at the station and inputs from 1 to 16. The wiring
reference stays independent of the station's network representation.

```python
from gleiswerk.feedback import decode, parse_addresses, query

addresses = parse_addresses(["1:1", "1:16", "2:1"])
requests = [query(address) for address in addresses]
reading = decode(bytes.fromhex("0023030008 00000011 00010005"))
```

The example decodes a simulated change to occupied on 2:1. Repeated
reports describe absolute states. Ignore a result of `None` and leave
an input unknown until it receives a valid reading.

## Protocol evidence

Märklin's [CAN protocol 2.0](https://streaming.maerklin.de/public-media/cs2/cs2CAN-Protokoll-2_0.pdf#page=40)
defines the identifier and 13-byte network frame on pages 5–7, the
device and contact fields on page 38 and S88 Event on page 40.
The only outgoing operation is command 0x11 with the response bit
clear (0x22) and four data bytes. This requests current state. The
five-byte registration operation and legacy register polling are excluded.

The following independent test vectors use network byte order. Both
replies and notifications carry the response bit (0x23), length 8,
device and contact, old and new states and two timing bytes. Only
binary states are supported. The timing field does not determine occupancy.

| Wiring | Current-state query | Example report | New state |
| --- | --- | --- | --- |
| 1:1 | `0022471104 00000001 00000000` | `0023030008 00000001 01010000` | occupied |
| 1:16 | `0022471104 00000010 00000000` | `0023030008 00000010 010000ac` | free |
| 2:1 | `0022471104 00000011 00000000` | `0423030008 00000011 00010005` | occupied |

## Pending physical verification

The fixtures assume device identifier 0 for local feedback and one-based
contact `16 × (module − 1) + input`. A [CS3 implementation account](https://mobatron.4lima.de/2024/08/wlan-rueckmelder-fuer-maerklin-hardware)
describes identifier 0 for local inputs. The protocol allows configurable
identifiers. The query uses a fixed client hash of 0x4711. Its uniqueness
on the actual bus is unverified. The 16-bit field limits encoding and
says nothing about hardware capacity.

Verify device, contact order, binary states and delivery of changes
without registration on the physical layout in
[issue #9](https://github.com/micknudsen/gleiswerk/issues/9).
No physical platform has been verified.

## Terminal monitor

[Install a development build](../README.md#try-a-development-build).
Substitute the station IP and the inputs you wired, for example

```sh
gleiswerk-monitor 192.168.1.100 1:16 2:1 2:2
```

The monitor needs no world file or browser. It validates all references,
then opens a TCP stream on port 15731, following the
[CS3 connection convention](https://trainpanel.com/en/docs/hardware/cs3-connection).
The receiver is active before the first query. Each input starts
`unknown` and becomes `occupied` or `free` only after a valid reading.
The terminal shows local timestamps with a UTC offset. A change to one
input can arrive while others still await their first reading.

Press Ctrl+C to stop, including during recovery. When TCP reports a
lost connection, all inputs immediately become unknown. The monitor
waits one second between attempts and allows ten seconds to connect.
It requests every reading again after reconnecting. If one input has
yet to report, its state stays unknown even if it was previously free.

TCP keepalive uses the operating system's timing. Detection of a silent
network failure can take longer than a clean stream closure. A quiet
detector alone gives no indication of connection loss.

Automated tests use a scripted station on loopback. Verify the recovery
time and fresh stationary readings on the real layout in
[issue #10](https://github.com/micknudsen/gleiswerk/issues/10).
