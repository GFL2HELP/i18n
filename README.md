# GFL2HELP i18n

Supported languages:
- Deutsch (German)
- English
- Español (Spanish)
- Français (French)
- 日本語 (Japanese)
- 한국어 (Korean)
- Русский (Russian)
- ภาษาไทย (Thai)
- Tiếng Việt (Vietnamese)

## Structure

`locales/<lang>.json` — translation files (`en.json` is the reference).

## Translation guidelines

1. Open the file for the language you want to translate (for example, `locales/es.json` for Spanish).
2. Only translate values; do not change, add, or remove keys.
3. Keep all variables in braces unchanged, including every occurrence (for example, `{name}`).
4. Do not edit `en.json`; it is the reference file.

Example:

```json
{
  "dispatchGift": {
    "set1": "Gift Box I"
  },
  "weapons": {
    "signatureOf": "Signature weapon of {name}"
  }
}
```

## Create a pull request

1. Sign in to GitHub and open the translation file you want to change.
2. Click the pencil icon to edit the file. GitHub may create a fork of the repository for you.
3. Edit the values and click **Commit changes**. Enter a short description and follow the prompts to propose your changes on a new branch.
4. Click **Create pull request**, describe the language and changes, and submit it.
5. Check the pull request's **Checks** tab. If a check fails, use its output to correct the file and commit the fix to the same branch.
