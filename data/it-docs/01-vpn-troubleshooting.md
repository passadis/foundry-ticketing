# VPN Troubleshooting

Applies to: Contoso GlobalConnect VPN client (Windows and macOS)

## "VPN drops every hour" / frequent disconnects

This is almost always caused by the client's idle-timeout renegotiation setting conflicting with aggressive Wi-Fi power-saving. Try these steps in order:

1. Open GlobalConnect client → **Settings** → **Connection** and set **Renegotiation interval** to `240` minutes (default is 60, which is the most common cause of hourly drops).
2. On Windows, disable Wi-Fi adapter power saving: Device Manager → Network adapters → your Wi-Fi adapter → Properties → **Power Management** tab → uncheck "Allow the computer to turn off this device to save power."
3. On macOS, disable "Wake for network access" under System Settings → Battery → Options.
4. If drops continue on home Wi-Fi specifically, switch the VPN protocol from `IKEv2` to `SSTP` in client settings — some consumer routers throttle long-lived IKEv2 sessions.

## Cannot connect at all ("Error 809" or "Error 812")

- Error 809 usually means UDP 500/4500 is blocked by a local firewall or hotel/airport Wi-Fi. Switch protocol to SSTP (uses TCP 443, rarely blocked).
- Error 812 means your account's VPN access group hasn't synced yet after a recent role change. This resolves automatically within 4 hours; if it's urgent, this requires IT to manually refresh the access group and needs a ticket.

## Split tunneling

Split tunneling is **disabled by default** for all Contoso staff per security policy — all traffic routes through the VPN when connected. Exceptions for specific SaaS tools require manager approval and are handled case by case; this always requires a ticket with manager sign-off attached.

## Still not working?

If you've tried the above and the VPN still won't hold a stable connection, this needs a ticket — include your OS version, GlobalConnect client version (Help → About), and whether the issue happens on Wi-Fi, wired, or both.
