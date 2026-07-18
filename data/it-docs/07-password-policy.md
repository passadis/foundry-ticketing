# Password Policy & Account Lockouts

Applies to: Contoso Entra ID accounts

## Password requirements

- Minimum 14 characters, must include at least one number and one symbol.
- No expiration-based rotation (Contoso follows current NIST guidance — passwords don't expire on a timer, only on suspected compromise).
- Cannot reuse any of your last 10 passwords.
- Passphrases are encouraged over complex short passwords (e.g. `correct-horse-battery-staple-42` is stronger and easier to remember than `P@ssw0rd!`).

## I'm locked out after too many failed attempts

Accounts auto-unlock after 30 minutes. If you need access sooner, use **Reset password** at `myaccount.contoso.com` (requires MFA) — this also clears the lockout immediately. No ticket needed for a standard lockout.

## I forgot my password and can't complete MFA either

If you can't complete self-service reset because MFA is also unavailable, follow the MFA Reset doc's "lost all methods" process — the same identity-verification ticket covers both password and MFA reset in one go, no need to file two tickets.

## Setting up a passphrase for a shared/service account

Service accounts (used by applications, not people) follow a different process entirely and are never self-service — this always requires a ticket, since service account credentials need to be stored in the Contoso secrets vault and rotation ownership assigned to a specific team.

## Suspicious password reset email

Contoso will never ask you to reset your password via a link in an unsolicited email. If you receive one, don't click it — forward it to IT and this requires a ticket marked **urgent** so the sender can be blocked and, if needed, other targeted employees warned.
