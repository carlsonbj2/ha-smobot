from typing import Any

import voluptuous as vol
from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import (
    CONF_DEVICE_ID,
    CONF_MODEL,
    CONF_PASSWORD,
    CONF_PROTOCOL,
    CONF_HOST,
)
from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig

from .const import DOMAIN, LOGGER


class SmoBotFlowHandler(ConfigFlow, domain=DOMAIN):
    """Config flow for SmoBot."""

    VERSION = 1
    MINOR_VERSION = 1

    """My config flow."""

    def __init__(self):
        """Initialize the config flow."""
        self._discovered_host: str | vol.Undefined = vol.UNDEFINED

    async def async_step_dhcp(
        self, discovery_info: DhcpServiceInfo
    ) -> ConfigFlowResult:
        """Handle DHCP discovery.

        Args:
            discovery_info: Contains ip, hostname, and macaddress
        """
        # Extract info from DHCP discovery
        host = discovery_info.ip
        mac_address = discovery_info.macaddress

        formatted_mac = format_mac(mac_address)
        await self.async_set_unique_id(formatted_mac)

        # If device is already configured, update the host/port in case
        # the IP address changed due to DHCP reassignment
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})

        # Store discovered information for later steps
        self._discovered_host = host

        # Set title placeholders for the flow
        self.context["title_placeholders"] = {"name": host}

        # Show confirmation form to user
        return await self.async_step_confirm_discovery()

    async def async_step_confirm_discovery(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        """Confirm discovery and create entry."""
        if user_input is not None:
            # User confirmed, create the config entry
            return self.async_create_entry(
                title="SmoBot",
                data={
                    CONF_HOST: self._discovered_host,
                },
            )

        # Show confirmation form
        return self._show_more_info_form("confirm_discovery", self._discovered_host)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the user step."""
        if not user_input:
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema({vol.Required(CONF_HOST): str}),
            )

        await self._async_handle_discovery_without_unique_id()

        #     self._device_id = user_input[CONF_DEVICE_ID]
        #     await self.async_set_unique_id(self._device_id.lower())
        #     self._abort_if_unique_id_configured()

        return self.async_create_entry(
            title="SmoBot",
            data={
                CONF_HOST: user_input[CONF_HOST],
            },
        )

    # async def async_step_more_info(
    #     self, user_input: dict[str, Any] | None = None
    # ) -> ConfigFlowResult:
    #     if user_input is not None and CONF_HOST in user_input:
    #         return self.async_create_entry(
    #             title=self._device_id,
    #             data={
    #                 CONF_DEVICE_ID: self._device_id,
    #                 CONF_HOST: user_input[CONF_HOST],
    #             },
    #         )
    #     return self._show_more_info_form("more_info")

    def _show_more_info_form(
        self,
        step_id: str,
        host: str | vol.Undefined = vol.UNDEFINED,
    ) -> ConfigFlowResult:
        """Show the more_info form."""
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema({vol.Required(CONF_HOST, default=host): str}),
        )
