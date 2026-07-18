# Multi-Factor Authentication (MFA) Reset

Applies to: Contoso Entra ID accounts (all staff)

## I got a new phone and lost my authenticator app

Self-service recovery is available if you still have access to **any one** of your other registered methods (backup phone number, second authenticator device, or your 8 printed recovery codes issued at onboarding):

1. Go to `myaccount.contoso.com/security` from any browser.
2. Sign in with your password and complete MFA using the remaining method.
3. Under **Security info**, remove the old authenticator entry and select **Add method** → **Authenticator app** to register the new device.

## I lost all my MFA methods at once

If you have no remaining registered method (e.g. phone was lost and it was your only method), self-service recovery is not possible — Contoso security policy requires identity verification by IT before MFA can be reset on an account with zero remaining factors. **This always requires a ticket.** Include your employee ID and be prepared for a video call to verify identity, since this is a common phishing/social-engineering target.

## I'm getting MFA prompts constantly ("MFA fatigue")

This is usually caused by a background sign-in from an old, still-authorized device (an old laptop, a stale mobile session, or a service account misconfiguration). Check `myaccount.contoso.com/security` → **Recent activity** for sign-ins you don't recognize.

- If all recent sign-ins look legitimate, go to Security info → your authenticator method → increase the "number matching" prompt detail so you can see which app triggered it.
- If you see a sign-in you do **not** recognize, do not approve any further prompts and this requires a ticket immediately — mark it urgent, this may be a compromised credential.

## Recovery codes are running low

Recovery codes are single-use. If you're down to 2 or fewer, generate a fresh batch yourself at `myaccount.contoso.com/security` → **Recovery codes** → **Regenerate**. This invalidates all old codes, so store the new set somewhere safe (not in email).
