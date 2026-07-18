# Shared Drive & Finance Share Access

Applies to: Contoso SharePoint document libraries and the `\\contoso-fs01\finance` shared drive

## Requesting access to a team's shared drive

Most team SharePoint libraries use self-service access requests: navigate to the library, and if you lack permission you'll see a **Request access** button that notifies the library owner directly — no ticket needed, this is between you and the owner.

## Requesting access to the Finance share specifically

The `finance` share (and any SharePoint library tagged **Restricted — Finance**) is access-controlled separately from normal team drives because it contains payroll, vendor contract, and audit data. Access here always requires a ticket, and is never self-service, regardless of your role or manager. The ticket must include:

- The specific subfolder(s) needed (not blanket access to the whole share)
- Business justification
- Your manager's approval (IT will follow up with your manager directly if it's not already attached)

Typical turnaround is 1–2 business days because Finance leadership must co-sign the approval.

## I had access before but it's gone now

Access to Restricted-tagged libraries expires automatically after 90 days of inactivity or on a role change, as a compliance control — this is expected behavior, not a bug. If you still need access, this requires a new ticket following the same process as a first-time request.

## "Access Denied" on a drive I should have rights to

First confirm you're connected to VPN if working remotely — several shares are only reachable on the internal network. If you're on VPN and still blocked, this requires a ticket; include the exact path and the error screenshot.
