# Changelog

All notable changes to the MPEP Psychrometric Chart & Calculator.

## [1.0.1] - 2026-12-08

- Start with a blank chart: no sample points and no connector on first load.
- First point can be added immediately; connector controls prompt for two plotted points.

## [1.0.0] - 2026-12-07

First complete release candidate.

### Added

- Full psychrometric chart with saturation, relative humidity, wet-bulb, enthalpy, and
  specific volume lines.
- Humidity ratio on the right axis with lb/lb and gr/lb scales.
- Slanted enthalpy scale, 1 Btu minor lines, 5 Btu major lines, wet-bulb numbers on the
  curve, and specific-volume labels parallel to their lines.
- Pressure by elevation, psia, or in Hg, with the chart redrawing at the entered
  pressure.
- Up to 8 state points with RH, wet bulb, dew point, or W input.
- Add, edit, delete, rename, plot/unplot, and sequential A-H relabeling after delete.
- Any-pair connectors with direction, swap, remove, and per-segment delta T/W/h.
- Click-to-place with 1 F and 0.0002 lb/lb snapping.
- Low (-20 F) and high (150 F) range toggles with a dynamic enthalpy scale.
- Full constant-property crosshair and numeric readout (DB, W, DP, WB, RH, h, v).
- Per-point expandable advanced properties.
- One-page Letter-landscape print, up to 8 points and 4 connectors.
- PNG export with chart, point table, pressure/range metadata, and date.
- Numeric self-test (`?selftest=1` or `window.MPEPSelfTest()`).
- Embedded MPEP logo; single-file delivery.
- Published at `/psychrometrics/` on 2026-12-08.

### Changed

- Layout matches the ASHRAE Psychrometric Chart No. 1 label placement.
- Removed the second chart/table view, footer, source note, and chart legend.
- Header carries Print, Export PNG, and the course CTA.

### Deferred

- Free-text annotations.
- Process presets (coil ADP, bypass factor, mixing).
- Shareable URLs and local auto-save.
- SI units.
- Thinkific embed.

### Known issues

- Dense chart with both low and high range toggles on.
- Google Fonts is the only runtime external request.

