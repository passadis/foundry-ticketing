# Printer & Scanner Setup

Applies to: Contoso office printers (all locations use the "Contoso-Print" fleet)

## Connecting to an office printer

1. On a Contoso-managed laptop, open **Contoso Self Service** (macOS) or **Software Center** (Windows) and install "Contoso-Print Driver Package" — this auto-configures every printer on your floor, you don't need to add them individually.
2. Print a test page from any app — the nearest printer to your desk is pre-set as default based on your assigned desk location in the directory.
3. To print to a different floor/location, select it from the printer list in your OS print dialog; no separate driver install is needed since the package covers the whole fleet.

## Printer is out of toner / paper / jammed

These are handled by Facilities, not IT — no ticket needed. Each printer has a QR code on the front panel that reports the issue directly to Facilities' queue. For a jam, most Contoso-Print models have a clearly labeled release lever; consult the quick-reference card taped inside the front panel.

## Scan-to-email isn't working

This is IT-owned. Confirm you're scanning to your own `@contoso.com` address (scan-to-email only works for internal addresses, as an anti-data-exfiltration control). If you are, and it's still failing, this requires a ticket — include the printer's asset tag number (on a sticker on the side).

## Setting up a departmental printer for a new team

Provisioning a new printer or moving one between floors is a Facilities + IT joint process. This requires a ticket to IT so the device can be added to the Contoso-Print driver package and network-registered, in addition to any physical relocation request you file with Facilities separately.
