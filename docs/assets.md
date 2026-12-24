# ArenaHub — Visual Assets

## 1. Facility Imagery

All six facility images were generated using OpenAI's image generation tools specifically for the ArenaHub demonstration project.

The images depict fictional sporting facilities and are not photographs of actual commercial venues. They do not represent an affiliation with any existing sporting organization or facility operator.

| Asset | Subject |
|---|---|
| `northpoint-ice-arena.webp` | Ice hockey arena |
| `summit-ice-arena.webp` | Ice hockey arena |
| `riverside-court.webp` | Basketball court |
| `lakeside-tennis-centre.webp` | Tennis court |
| `cedar-valley-field.webp` | Soccer stadium |
| `horizon-volleyball-court.webp` | Volleyball court |

## 2. Art Direction

ArenaHub follows an Industrial Athletic visual identity, combining monochromatic sporting imagery, industrial architecture, bold typography, and orange accents.

The visual identity is independently developed and is not affiliated with any professional sports franchise.

## 3. Image Optimization

Images are processed using Python and Pillow.

- Source format: PNG
- Distribution format: WebP
- Maximum dimensions: 1200 × 1200 pixels
- Compression quality: 85
- Resampling method: Lanczos
- Approximate aggregate file size reduction: 95%

## 4. Asset Processing Pipeline

Original images are stored locally in `assets/originals/` and excluded from version control.

Optimized images are stored in `backend/static/images/` and included in the repository.

To regenerate the optimized assets, install the development dependencies from the project root:

```bash
python -m pip install -r requirements-dev.txt
```

With the original PNG files available locally, run:

```bash
python scripts/optimize_images.py
```

## 5. Typography

ArenaHub uses the following open-source typefaces:

- Barlow Condensed — display typography
- Inter — body typography
- IBM Plex Mono — technical labels and metadata

All three typefaces are distributed under the SIL Open Font License 1.1.

Fonts are currently loaded through Google Fonts. Local hosting and inclusion of the relevant license files are planned before final deployment.

## 6. Future Assets

Any additional third-party visual assets must have appropriate usage permissions and documented attribution where required.

## Homepage Hero Image

- Asset: `hero-hockey-tunnel.webp`
- Source: Original AI-generated imagery using OpenAI image tools.
- Subject: Fictional hockey player in an industrial arena tunnel.
- Visual direction: Black and charcoal with orange backlighting.
- Maximum optimization dimensions: 1920 × 1920 pixels.
- Output format: WebP.
- Original size: 1611.7 KB.
- Optimized size: 68.7 KB.
- Size reduction: 95.7%.

The image does not intentionally depict any real athlete,
team, or official sports organization branding.

Hero images use the `hero-` filename prefix to receive
higher-resolution processing in the optimization script.