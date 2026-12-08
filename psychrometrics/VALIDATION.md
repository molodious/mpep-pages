# MPEP Psychrometric Chart - Validation

Date: 2026-12-04
Build: `psychrometrics.html`

Reference basis:

- ASHRAE Handbook - Fundamentals (2025), Chapter 1, I-P equations.
- NCEES PE Mechanical Reference Handbook 2.0, page 376, ASHRAE Chart No. 1, for the
  chart layout and label placement.
- Dayton ASHRAE psychrometrics page for spot checks only. Its in-Hg conversion is low
  by 0.38%, so it is not used as the reference.

## Automated self-test

Run either:

- Open `psychrometrics.html?selftest=1` and check the console table, or
- Call `window.MPEPSelfTest()` in the browser console.

The test covers 8 cases x 5 properties (W, wet bulb, dew point, enthalpy, specific
volume). Result on 2026-12-04: **40 passed, 0 failed**.

## Reference cases

| Case | Pressure | Input | W (lb/lb) | WB (F) | DP (F) | h (Btu/lb) | v (ft3/lb) |
|---|---|---|---|---|---|---|---|
| 75 F, 50% RH | 14.696 psia | 75 F, 50% | 0.009236 | 62.553 | 55.182 | 28.107 | 13.679 |
| 95 F, 40% RH | 14.696 psia | 95 F, 40% | 0.014132 | 75.076 | 66.928 | 38.391 | 14.301 |
| 20 F, 50% RH (ice) | 14.696 psia | 20 F, 50% | 0.001070 | 16.623 | 6.023 | 5.945 | 12.113 |
| 100 F, 20% RH | 14.696 psia | 100 F, 20% | 0.008149 | 69.117 | 51.816 | 33.008 | 14.294 |
| 60 F, 100% RH | 14.696 psia | 60 F, 100% | 0.011041 | 60.000 | 60.000 | 26.410 | 13.333 |
| 70 F, 0% RH | 14.696 psia | 70 F, 0% | 0.000000 | 43.494 | -459.67 | 16.800 | 13.353 |
| 75 F, 50% RH at 5,000 ft | 12.228 psia | 75 F, 50% | 0.011133 | 61.761 | 55.182 | 30.184 | 16.490 |
| 95 F, 40% RH at 5,000 ft | 12.228 psia | 95 F, 40% | 0.017062 | 74.106 | 66.928 | 41.624 | 17.267 |

Tolerances used by the self-test:

- W: 0.00002 lb/lb
- Wet bulb and dew point: 0.15 F
- Enthalpy: 0.06 Btu/lb
- Specific volume: 0.04 ft3/lb

The reference values come from the same equations as the spec, rounded to six decimals
for fixtures. They are checked against the ASHRAE chart and the Dayton page where the
Dayton pressure correction is accounted for.

## Manual QA checklist

Pressure:

- Elevation 0 / 5,000 / 30,000 ft; psia 2 / 14.696 / 20; in Hg 4 / 29.921 / 40.
- Switching modes preserves the current pressure and updates the label/unit.
- Invalid pressure shows the range error and leaves the last valid chart in place.
- Chart, table, cursor, connector deltas, and metadata all redraw at the new pressure.

State points:

- Add via RH, wet bulb, dew point, and W.
- Edit an existing point, including changing basis and label.
- Delete a point; connectors referencing it are removed.
- Delete a lettered point; remaining letters relabel sequentially (D removed, E becomes D).
- Custom labels disable automatic relabeling.
- Plot/unplot a point; chart and connector lists update.
- Validation: wet bulb > dry bulb, dew point > dry bulb, RH outside 0-100, W above
  saturation, dry bulb at/above boiling point, duplicate label, ninth point.
- Off-chart points are flagged in the table.

Connectors:

- Add any pair; same-point and duplicate connectors are rejected.
- Swap reverses the arrow and the delta signs.
- Remove deletes only that segment.
- Chart draws all active segments; deltas match the points.

Click-to-place:

- Click empty chart space; point snaps to 1 F and 0.0002 lb/lb.
- New point is W-basis, selected, and editable.
- Clicking a marker selects it instead of creating a duplicate.
- Clicking above saturation shows an error.
- At 8 points, clicking shows the cap error.

Ranges:

- Default, low only, high only, both.
- Enthalpy scale starts at 0 in the low window; top-edge h labels appear in high mode.
- Off-chart flags update when a point falls outside the chosen window.
- Metadata shows the active range.

Advanced properties:

- Hidden by default; per-point chevron expands the grid.
- Values update after editing the point or changing pressure.
- Expanded rows are hidden in print.

Print:

- 8 points and 4 connectors print on one Letter-landscape page.
- Range card, editor, range selectors, and advanced rows are hidden.
- Chart, table, connector deltas, pressure, range, and print date are present.
- No footer/source note.

PNG:

- Exports the chart plus the point table at 2000 px width.
- Title, pressure/range metadata, table, and date are included.
- Cursor and UI chrome are excluded.

Browser smoke test:

- Chrome, Edge, Firefox, Safari current versions.
- No console errors on load, add, edit, delete, pressure change, range change, print, PNG.

## Known limitations

- The chart is dense with both low and high toggles on; individual windows are cleaner.
- Google Fonts is the only external runtime request; the system fallback is acceptable
  offline.
- The PNG uses canvas text and relies on the loaded fonts; if they fail, it falls back.
- The pressure window stops at 2 psia to stay below the boiling point at 110 F.

