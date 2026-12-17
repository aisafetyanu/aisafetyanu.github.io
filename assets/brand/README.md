# AI Safety ANU brand assets

Logo files for AI Safety ANU, a student society at the Australian National University.

## Name

- Full name: AI Safety ANU
- Abbreviation: AISANU
- Tagline: Taking AI risks seriously
- Web address: aisafetyanu.com

## Colours

| Role | Value |
|---|---|
| Line, and the web address on the banner | `#DB7B01` |
| Tagline | `#767676` |
| Black ground | `#000000` |
| White ground | `#FFFFFF` |
| Letters on black | `#FFFFFF` |
| Letters on white | `#111111` |

Contrast of the line colour: 6.8 : 1 on black, 3.1 : 1 on white.
Contrast of the tagline grey: 4.6 : 1 on black, 4.5 : 1 on white.

## Typeface

Poppins (SIL Open Font License): Bold for the logo letters, Medium for the tagline, web address and supporting text.

In the logo files all letters are outlines, so no font is needed to display them.

## The marks

- **Avatar:** "AIS" stacked over "ANU". A line runs between the two words, turns through a quarter-circle corner and rises beside the S. The content fits inside a circle, so it can be cropped round.
- **Favicon:** the same mark, fitted to the square.
- **Wordmark:** "AI Safety" underlined by the same line, which turns up after the y; "ANU" sits to the right of the vertical. The tagline sits beneath, the same width as "AI Safety".
- **Banner:** the wordmark with the web address beneath "ANU".

In the logo the abbreviation is set as "AIS" and "ANU", not as one word.

Plain-text version:

```
AIS│
───╯
ANU
```

## Files

`svg/` holds the scalable versions and `png/` the same files as images.

| File | Contents |
|---|---|
| `avatar-black`, `avatar-white` | Square avatar on a ground (1024 px) |
| `avatar-transparent-for-dark-backgrounds` | White letters, no ground |
| `avatar-transparent-for-light-backgrounds` | Dark letters, no ground |
| `wordmark-black`, `wordmark-white` | Wordmark with tagline on a ground (2400 px wide) |
| `wordmark-transparent-for-dark-backgrounds` | White letters, no ground |
| `wordmark-transparent-for-light-backgrounds` | Dark letters, no ground |
| `wordmark-no-tagline-*` | Wordmark without the tagline, no ground |
| `*-transparent-all-white`, `*-transparent-all-black` | Single colour |
| `lockup-1600x480-black`, `lockup-1600x480-white` | Wordmark centred on a 1600 x 480 frame |
| `banner-1500x500-black`, `banner-1500x500-white` | Wordmark and web address on a 1500 x 500 frame |
| `cover-2400x800-black`, `cover-2400x800-white` | Wordmark small and centred on a 2400 x 800 frame, with wide clear margins, for profile headers that crop the image or overlap it with an avatar |
| `favicon.svg`, `favicon-16` to `favicon-512` | Favicon at 16, 32, 48, 180, 192 and 512 px |

Elsewhere in this repository, built from the same source:

| File | Contents |
|---|---|
| `/favicon.ico` | Favicon at 16, 32 and 48 px |
| `/apple-touch-icon.png` | Favicon at 180 px |
| `/assets/favicon.svg` | Favicon |
| `/assets/wordmark.svg` | Wordmark for dark backgrounds |
| `/assets/share.png` | Link-preview image, 1200 x 630 |

## Rebuilding

```
python3 assets/brand/src/build_logo.py
```

Requires Python 3 with fontTools and Pillow, and `rsvg-convert` (librsvg). The fonts are in `src/fonts/` with their licence.
