# Bus messages

<!-- agent-hint
covers: handled and sent bus messages, session rule, volume scale, mute, camera, vibration, HiveMind
source: ovos_PHAL_plugin_termux/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md, docs/index.md
-->

This page lists the bus messages that the plugin receives and sends, with the rules for each group.

## Session rule

The plugin acts on a volume or camera message only when its session ID equals the session ID of the PHAL bus client.
In the `ovos_PHAL` service that ID is `default`.
A message without a session belongs to the `default` session.
The plugin ignores a message from another session and sends no answer.
The vibration events do not use this rule.

## Volume

| Message | Data | Result |
|---|---|---|
| `mycroft.volume.get` | none | Sends `mycroft.volume.get.response`. |
| `mycroft.volume.set` | `percent` (`0` to `1`, required), `play_sound` (default `true`) | Sets the volume. |
| `mycroft.volume.increase` | `percent` (default `0.1`), `play_sound` (default `true`) | Raises the volume. |
| `mycroft.volume.decrease` | `percent` (default `-0.1`), `play_sound` (default `true`) | Lowers the volume. |
| `mycroft.volume.mute` | none | Sets the stream to level 0. |
| `mycroft.volume.unmute` | none | Raises the level of a muted stream. |
| `mycroft.volume.mute.toggle` | none | Mutes or unmutes. |

The values of `percent` are fractions: `0.5` is 50 %.

- The plugin converts the fraction to a level of the stream and rounds toward zero. With a stream maximum of 15, `0.5` gives level 7.
- `mycroft.volume.set` limits `percent` to the range `0` to `1`.
- `mycroft.volume.decrease` accepts a positive or a negative `percent`, and lowers the volume in both cases.
- With a `percent` of `0`, `mycroft.volume.increase` and `mycroft.volume.decrease` use a step of `0.15`.
- `play_sound` must be a boolean. Another type gives an error, and the volume does not change.

A decrease has no lower limit ([issue 8](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux/issues/8)).
When the step is larger than the volume, the plugin can send a level below 0 to `termux-volume`.

### Answer

The answer `mycroft.volume.get.response` has two fields.

| Field | Value |
|---|---|
| `percent` | The level of the stream divided by its maximum, `0` to `1`. |
| `muted` | The mute flag of the plugin. |

The plugin also sends this answer after a set, increase, decrease, mute, unmute or toggle.
It does this only when the session ID of the PHAL bus client is `default`.

### Mute

`muted` is a flag that the plugin keeps. The plugin does not read it from the device.

- The flag is `false` when the plugin loads.
- The flag becomes `true` when the plugin sets level 0, and `false` when it sets another level.
- A volume change on the device does not change the flag.
- `mycroft.volume.unmute` does not change the volume when the flag is `false`.
- `mycroft.volume.unmute` does not restore the level from before the mute. It sets stream level 2 ([issue 7](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux/issues/7)).
- When the device volume changes during the mute and the plugin reads it, unmute sets that level.
- `mycroft.volume.mute.toggle` uses the flag to choose between mute and unmute.

## Camera

| Message | Data | Result |
|---|---|---|
| `ovos.phal.camera.ping` | none | Sends `ovos.phal.camera.pong`. |
| `ovos.phal.camera.get` | `path` (optional) | Takes a picture. |

The plugin also sends `ovos.phal.camera.pong` when it loads. It does not check that the device has a camera.

With `path`, the plugin expands `~`, makes the parent folder and runs `termux-camera-photo` with that path.
It sends no answer, and it does not use `camera_id`.
[ovos-skill-camera](https://github.com/OpenVoiceOS/ovos-skill-camera) sends a `path`, so `camera_id` has no effect on its pictures.
The `path` must have a folder part: a file name alone, such as `photo.jpg`, gives an error.

Without `path`, the plugin takes the picture with the camera `camera_id` into `~/.termux_camera.png`.
It sends `ovos.phal.camera.get.response` and deletes the file.
The field `b64_frame` of the answer holds the file in base64.

## Vibration

The plugin registers these events. A key in the [README](../README.md#configuration) belongs to each one.

| Message | Data | Result |
|---|---|---|
| `recognizer_loop:record_begin` | none | No vibration. |
| `recognizer_loop:record_end` | none | No vibration. |
| `recognizer_loop:sleep` | none | No vibration. |
| `recognizer_loop:speech.recognition.unknown` | none | No vibration. |
| `complete_intent_failure` | none | No vibration. |

The handlers of these events do not accept the message argument.
Each event raises a `TypeError`, and `termux-vibrate` does not run.
See [issue 6](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux/issues/6).

## Sent messages

| Sent message | When |
|---|---|
| `mycroft.volume.get.response` | After a volume request. After a volume change, only when the session ID of the PHAL bus client is `default`. |
| `mycroft.audio.play_sound` | Before a set, increase or decrease with `play_sound`. The data is the URI `snd/blop-mark-diangelo.wav`. |
| `ovos.phal.camera.pong` | When the plugin loads, and after a ping. |
| `ovos.phal.camera.get.response` | After a picture request without `path`. |

## HiveMind

The session rule also applies on a HiveMind satellite.
The [HiveMind voice satellite](https://github.com/JarbasHiveMind/HiveMind-voice-sat) loads PHAL plugins when `ovos-PHAL` is installed.
Its bus client has its own session ID, not `default`.
There, the plugin acts only on volume and camera messages that carry that session ID.
It sends the volume answer for `mycroft.volume.get`, and it sends no answer after a volume change.

A HiveMind server accepts from a client only the message types in the allow list of that client.
To let a satellite send the volume answer to the server, run these commands on the server.
The first command prints the node ID of each client.

```bash
hivemind-core list-clients
hivemind-core allow-msg "mycroft.volume.get.response" <node_id>
```

---

[Home](index.md)
