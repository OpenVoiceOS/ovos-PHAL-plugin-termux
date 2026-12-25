# ovos-PHAL-plugin-termux

<!-- agent-hint
covers: what the plugin does, install from a clone, configuration keys, one bus client example
source: ovos_PHAL_plugin_termux/__init__.py, setup.py, requirements.txt
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin controls the volume and the camera of an Android device that runs Termux.
The [PHAL service](https://github.com/OpenVoiceOS/ovos-PHAL) loads it.
The plugin receives bus messages and runs the commands `termux-volume` and `termux-camera-photo`.

The plugin also has settings for vibration, but the device does not vibrate ([issue 6](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux/issues/6)).

## Install

The device needs Termux, the Termux:API app and the `termux-api` package ([Termux:API](https://wiki.termux.com/wiki/Termux:API)):

```bash
pkg install termux-api
```

The plugin is not on PyPI. Install it from a clone, in the environment that runs the PHAL service:

```bash
git clone https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux
uv pip install ./ovos-PHAL-plugin-termux ovos-PHAL
```

Then start the PHAL service with the `ovos_PHAL` command, or restart it.
The package requires an `ovos-plugin-manager` version below 3.0.0.

## Configuration

The plugin reads its section under `PHAL` in `mycroft.conf`.
All keys are optional, and the service loads the plugin without a section.

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-termux": {
      "stream": "music",
      "camera_id": 0
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `enabled` | `true` | With `false`, the PHAL service does not load the plugin. |
| `stream` | `"music"` | The volume stream that the plugin controls. Use a stream name that `termux-volume` prints. |
| `camera_id` | `0` | The camera for a picture request that has no `path`. |
| `vibrate_on_record_start` | `false` | No vibration, see [issue 6](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux/issues/6). |
| `vibrate_on_record_end` | `false` | No vibration, see issue 6. |
| `vibrate_on_sleep` | `false` | No vibration, see issue 6. |
| `vibrate_on_error` | `true` | No vibration, see issue 6. |

The plugin does not load when the `termux-volume` command is missing or the stream name is unknown.
The PHAL service writes the error to its log.

## Example

This client reads the volume and then sets it to 50 %.
Run it on a device where the messagebus and the PHAL service run.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait()

reply = bus.wait_for_response(Message("mycroft.volume.get"),
                              "mycroft.volume.get.response")
if reply:
    print(reply.data["percent"], reply.data["muted"])

bus.emit(Message("mycroft.volume.set", {"percent": 0.5}))
bus.close()
```

For voice control, use [ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume) for the volume and [ovos-skill-camera](https://github.com/OpenVoiceOS/ovos-skill-camera) for pictures.

## Documentation

| Page | What you get there |
|---|---|
| [Bus messages](docs/bus-messages.md) | Each message and its data, the volume and camera rules, HiveMind. |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | How the PHAL service loads and configures a plugin. |

## License

[Apache License 2.0](LICENSE)
