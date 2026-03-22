# SMOBOT Integration for Home Assistant

Custom integration for SMOBOT local control.

Initial implementation was heavily influenced by [ha-pitboss](https://github.com/dknowles2/ha-pitboss).

> **WARNING: THIS INTEGRATION HAS NO RELATIONSHIP WITH SMOBOT AND IS EXPERIMENTAL ONLY**
>
> **USE AT YOUR OWN RISK**

## Dependencies

This integration supports control of SMOBOT locally only, support for the cloud API is not implemented.  Based on initial library work by E.A. van Valkenburg in [eavanvalkenburg/smobot](https://github.com/eavanvalkenburg/smobot), my current test implementation [carlsonbj2/smobot](https://github.com/carlsonbj2/smobot) fixes a few bugs in the local polling mode and extends out status messages further.

**This integration will set up the following platforms:**

| Platform        | Description                                                     |
| --------------- | --------------------------------------------------------------- |
| `binary_sensor` | State of "lid open" detection                                   |
| `sensor` | Food probes, PID calculations, damper position                         |
| `climate`       | Controls grill temperature                                      |

## Known Issues

- The API doesn't give any way to determine if temperature readings are reported in Celsius or Fahrenheit, with a change made on the unit itself being the only way to set modes (that I can find).  The SMOBOT itself will allow you to set a 800C setpoint via the API which may be dangerous in some conditions.

## Usage

- Temperature setpoint control and readback of most sensors is only enabled when SOMBOT is in its active mode.  Otherwise control is locked out.  Remote start and shutdown is not supported.

## Installation

### HACS

If you have HACS, go to the three-dot menu and click `Custom
repositories`. Paste the link to the Github repository and select "Integration"
as the category.

### Manual

1. Using the tool of choice open the directory (folder) for your HA configuration (where you find `configuration.yaml`).
1. If you do not have a `custom_components` directory (folder) there, you need to create it.
1. In the `custom_components` directory (folder) create a new folder called `smobot`.
1. Download _all_ the files from the `custom_components/smobot/` directory (folder) in this repository.
1. Place the files you downloaded in the new directory (folder) you created.
1. Restart Home Assistant
1. In the HA UI go to "Configuration" -> "Integrations" click "+" and search for "smobot"

## Configuration is done in the UI

Power on SMOBOT and it *should* be detected automatically via DHCP monitoring. Manual input
of the IP address is supported if this fails. No cloud access necessary!