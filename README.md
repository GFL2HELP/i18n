# GFL2HELP i18n
Supported languages:
- Deutsch (German)
- English
- Español (Spanish)
- Français (French)
- 日本語 (Japanese)
- 한국어 (Korean)
- Русский (Russian)
- Português (Portuguese)
- ภาษาไทย (Thai)
- Tiếng Việt (Vietnamese)

## Structure
```locales/<lang>.json   # locales (en.json - reference)```

## Translation Guidelines
1. Navigate to the file you want to translate (e.g., `es` for Spanish)
2. Only translate the values, keep the keys unchanged
3. Do not translate variables in braces
 
Example:
```
{
	"dispatchGift": {
		"set1": "Gift Box I"
	},
	"weapons": {
		"signatureOf": "Signature weapon of {name}
	}
}
```
