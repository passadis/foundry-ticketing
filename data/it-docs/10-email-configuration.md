# Email Configuration & Mailbox Issues

Applies to: Contoso `@contoso.com` mailboxes (Exchange Online)

## Setting up email on a personal phone

Personal mobile devices can access `@contoso.com` email through the Outlook mobile app only (not the built-in Mail app) — this enforces Contoso's mobile data-protection policy without requiring full device management. Install Outlook from your phone's app store, sign in with SSO, and complete MFA. No ticket needed; this is self-service.

## Mailbox full / over quota

Standard mailbox quota is 100GB, which is rarely hit through normal use — if you're near the limit it's usually large attachments or an old mailbox that's never been cleaned up. Use **Manage Mailbox Size** in Outlook (File → Info → Mailbox Settings) to find and archive large items. If you're genuinely at quota after cleanup and need a temporary increase, this requires a ticket with business justification.

## Not receiving external email / emails going to spam

First check the **Junk Email** folder and, if found there, mark as "Not Junk" to retrain the filter. If legitimate external senders are consistently landing in spam, this requires a ticket — include a sample sender address so IT can review and adjust the spam filter's allow-list if appropriate (this isn't self-service, since spam filter rules are managed centrally to protect the whole organization).

## Setting up a shared/distribution mailbox for a team

Shared mailboxes (e.g. `support@contoso.com`) and distribution lists are not self-service — this always requires a ticket with the mailbox name, purpose, and list of members who need access, since shared mailboxes count against a separate license pool that Finance tracks.

## Email delegation ("send on behalf of")

Delegating send access to an assistant or team member is self-service: Outlook → File → Account Settings → **Delegate Access** → add the person and choose permission level. No ticket needed. This is different from a shared mailbox — delegation uses your own mailbox and identity.
