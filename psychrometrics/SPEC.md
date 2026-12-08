# MPEP Psychrometric Chart Tool - Specification

Status: P4 complete short of deployment. One-page print tested with 8 points and 4
connectors, PNG export (chart + point table), 40/40 numeric self-test, embedded logo,
compact per-point advanced rows, and deployment notes in `README.md`. Not published.
Date: 2026-12-04
Owner: Dan Molloy
Working name: MPEP Psychrometric Chart & Calculator

## 1. Purpose

A free, public web tool for MPEP students that calculates moist-air properties and plots
state points on a psychrometric chart, with optional connecting lines and process deltas.
It replaces the need to send students to a third-party calculator and gives them a chart
they can read, annotate, print, and reason about.

Primary audience: PE Mechanical exam candidates (HVAC & Refrigeration, Thermal & Fluids).
Secondary audience: Dan's course students using it live in office hours.

## 2. Goals

- One screen: enter a fully defined state, see every core property, plot it.
- A correct standard psychrometric chart that redraws at the entered pressure.
- Multiple labeled state points and explicit connectors with delta h, delta W, delta T.
- Click-to-place for quick what-if work, with the table as the authoritative source.
- Print one page and export a PNG for homework and lecture use.
- Look native to mechanicalpeexamprep.com.
- Match current ASHRAE Handbook of Fundamentals values within a documented tolerance.

## 3. Non-goals for v1

- No accounts, login, database, or server-side calculation.
- No saved work, shareable URLs, or LMS embed (phase 2).
- No process presets, coil ADP, bypass factor, or mixing mass balance (phase 2).
- No SI units (phase 2 candidate).
- No phone layout. Desktop/laptop first, tablet usable.
- No wind chill or heat index. They are not chart properties and are not on the exam.
- No psychrometric chart image tracing. All geometry is generated from the equations.

## 4. Decisions already made

| Area | Decision |
|---|---|
| Access | Public free page on mechanicalpeexamprep.com |
| Units | English (I-P) only |
| Chart | Full standard chart with cursor readout; zoom and drag in phase 2 |
| Pressure | Chart redraws at entered pressure |
| Range | Standard window, with toggles to extend low end, high end, or both |
| State input | RH / wet bulb / dew point selector plus humidity ratio |
| Points | Multi-point table, any pair can be connected |
| Outputs | Core fields always visible, advanced panel on demand |
| Rounding | PE/RHB convention, full precision retained internally |
| Teaching aids | Cursor readout; free-text annotations deferred |
| Export | One-page print and PNG |
| Accuracy | Current ASHRAE HOF, with a validation section |
| Hosting | Subpage, standalone single HTML file |
| Branding | Live site logo and palette |
| CTA | Header link to courses, no email capture |
| Default pressure | Sea level, 0 ft / 14.696 psia |
| Point cap | 8 points in v1 |
| High-end toggle | 150 F |
| Advanced panel | Full proposed list, no virtual temperature |

## 5. User experience

### 5.1 Page structure

1. Header band: MPEP logo, tool title, one-line description, link back to the site.
2. Work area, left to right:
   - Chart canvas (about 60-65% width).
   - Control panel (about 35-40% width): pressure, state entry, point table,
     advanced properties, actions.
2. Work area: chart plus a 440 px control panel.
3. No footer. A small metadata line under the chart carries sea level, pressure, units,
   and the print date.

### 5.2 Primary flow

1. Page opens at sea level with an empty state row.
2. Student sets pressure by elevation, psia, or in Hg.
3. Student adds a state: choose humidity basis, enter dry bulb and the basis value.
4. The row computes immediately. The point appears on the chart only if "Plot" is checked.
5. Repeat for more states. Each gets a label (A, B, C by default, editable).
6. Select two plotted points to connect them. The segment shows delta h, delta W, and
   direction. Deltas update when either endpoint changes.
7. Optional: click the chart to create a snapped point, then fine-tune it in the table.
8. Print or export.

### 5.3 Key interaction rules

- The table is the source of truth. A chart click creates a row with snapped values and
  the student can edit them; it never silently changes an existing row.
- A state can be computed without being plotted.
- Connectors only exist between plotted points.
- Maximum 8 state points in v1. At 8, the Add button disables with a short message.
- Deleting a point deletes its connectors after a confirmation.
- Editing pressure recomputes every point and redraws every curve. An out-of-range
  pressure shows a blocking message rather than a stale chart.
- Units are labeled on every input, column header, axis, and delta.

## 6. Inputs

### 6.1 Barometric pressure

Three mutually exclusive modes, mirroring common problem statements:

| Mode | Input | Range | Conversion |
|---|---|---|---|
| Elevation | feet | -1,000 to 30,000 ft | standard atmosphere |
| Absolute pressure | psia | 2.0 to 20.0 | as entered |
| Absolute pressure | in Hg | 4.0 to 40.0 | p = inHg x 0.491154 |

Standard atmosphere:

```
p_psia = 14.696 x (1 - 6.87535e-6 x z_ft)^5.2559
```

Notes:

- 14.696 psia and 29.921 in Hg are the sea-level references.
- Pressure limits keep the chart above the boiling point at 110 F: 2 psia minimum,
  which is about 27,000 ft. Extend the chart or clip at the boiling point before
  lowering the limit.
- The conversion is 1 in Hg = 0.491154 psia. The Dayton tool uses 0.489306, which is
  about 0.38% low. Do not copy that constant.
- The elevation formula is the troposphere approximation, valid to about 36,089 ft.
- Default on load: 0 ft / 14.696 psia (confirmed). Remember the last value only within
  the session.

### 6.2 State definition

Every state needs dry bulb plus exactly one humidity basis:

| Basis | Symbol | Range | Notes |
|---|---|---|---|
| Relative humidity | RH | 0 to 100% | stored as a fraction internally |
| Wet bulb | Twb | -148 to 392 F, and <= Tdb | thermodynamic wet bulb |
| Dew point | Tdp | -148 to 392 F, and <= Tdb | |
| Humidity ratio | W | 0 to Ws(Tdb, p) | lb water / lb dry air |

Dry bulb range: -148 to 392 F, matching the ASHRAE 41.6 scope used by the source tool.
Practical chart range is narrower; out-of-window points still compute but are flagged.

Validation messages, shown inline and in the row:

- "Dew point cannot exceed dry bulb."
- "Wet bulb cannot exceed dry bulb."
- "Relative humidity must be between 0% and 100%."
- "Humidity ratio exceeds saturation at this dry bulb and pressure."
- "Pressure is outside the supported range."
- "Results are outside the scope of ANSI/ASHRAE 41.6-1994."

### 6.3 Wind

Removed. No wind chill.

## 7. Calculation engine

All internal calculations use double precision. Rounding happens only at display.

Reference: 2025 ASHRAE Handbook - Fundamentals, Chapter 1, Psychrometrics, I-P edition.
Ideal-gas relations are used, consistent with the chart. The handbook notes these are
within about 0.7% of real-gas formulations over the normal HVAC range, which is
appropriate for a teaching tool. Real-gas (Herrmann) formulas are out of scope.

### 7.1 Saturation pressure

Temperature T in degrees Rankine: T = t_F + 459.67. Pressure in psia.

Over water, 32 F and above:

```
ln(pws) = C8/T + C9 + C10*T + C11*T^2 + C12*T^3 + C13*ln(T)

C8  = -10440.397
C9  = -11.294650
C10 = -0.027022355
C11 = 1.2890360e-5
C12 = -2.4780681e-9
C13 = 6.5459673
```

Over ice, below 32 F:

```
ln(pws) = C1/T + C2 + C3*T + C4*T^2 + C5*T^3 + C6*T^4 + C7*ln(T)

C1 = -10214.165
C2 = -4.8932428
C3 = -5.3765794e-3
C4 = 1.9202377e-7
C5 = 3.5575832e-10
C6 = -9.0344688e-14
C7 = 4.1635019
```

These are the Hyland-Wexler formulations used in the handbook and by the Dayton tool.
The 32 F boundary uses the water branch at exactly 32 F, matching the handbook.

### 7.2 Humidity ratio and partial pressure

```
W  = 0.621945 * pw / (p - pw)
pw = p * W / (0.621945 + W)
```

From RH: `pw = RH * pws(Tdb)`.
From dew point: `pw = pws(Tdp)`.
From wet bulb: solve the psychrometric equation in 7.5, then invert the first line.
From W: W is given directly.

Saturation humidity ratio: `Ws = 0.621945 * pws / (p - pws)`.

### 7.3 Relative humidity and degree of saturation

Given W:

```
mu = W / Ws                      (degree of saturation)
RH = mu / (1 - (1 - mu) * pws/p)
```

Given RH, `mu` is not needed for the main chain but is displayed.

### 7.4 Dew point

Inverse fit from the handbook, with a = ln(pw), pw in psia:

```
32 F <= Tdp <= 200 F:
Tdp = 100.45 + 33.193*a + 2.319*a^2 + 0.17074*a^3 + 1.2063*pw^0.1984

-49 F <= Tdp < 32 F:
Tdp = 90.12 + 26.142*a + 0.8927*a^2
```

At RH = 100%, return Tdb exactly. At RH = 0%, return -459.67 F (no water vapor).
This is a curve fit, not an exact inversion; error is under about 0.1 F in range.

### 7.5 Wet bulb

Thermodynamic wet bulb, handbook psychrometric equation:

```
W = ((1093 - 0.556*Twb) * Ws(Twb) - 0.240*(Tdb - Twb))
    / (1093 + 0.444*Tdb - Twb)
```

Given Tdb, W, and p, solve for Twb by bisection or Brent on the residual:

- Bracket: -148 F to Tdb.
- At Tdb the residual is >= 0 for unsaturated air.
- Tolerance: 1e-6 lb/lb in W, or 1e-4 F in Twb, whichever is tighter.
- If Tdb equals Tdp (saturated), Twb = Tdb.

Do not use the source tool's step-halving loop. Use a proper root finder and cap
iterations, returning an explicit error if it fails to converge.

### 7.6 Enthalpy, volume, density

```
h = 0.240*Tdb + W*(1061.06 + 0.444*Tdb)          Btu/lb dry air
v = 0.370486*(Tdb + 459.67)*(1 + 1.607858*W)/p   ft^3/lb dry air
rho = (1 + W)/v                                  lb moist air/ft^3
```

`0.370486 = 53.350/144`. Use 1.607858, the current handbook value. The source tool
uses 1.60776874, a 0.006% difference, and is not worth matching.

### 7.7 Advanced properties

Shown in a collapsible panel for the selected point, or as extra columns on demand:

```
specific humidity       q  = W/(1 + W)
absolute humidity       rv = W/v
mole fraction water     xw = W/(W + 0.621945)
molecular weight        mw = xw*18.015268 + (1 - xw)*28.966
gas constant            R  = 1545.3488/mw              ft-lbf/(lb-R)
internal energy         u  = h - R*(Tdb + 459.67)/778.169
sensible enthalpy       hs = Tdb*cpa(Tdb)
latent enthalpy         hl = h - hs
isentropic exponent     k  = cp/cv
speed of sound          c  = sqrt(k*R*(Tdb + 459.67)*32.17405)
```

Specific heats from Shapiro polynomials, T in R, Btu/(lb-R):

```
cpa = (3.653 - 0.7428e-3*T + 1.017e-6*T^2 - 0.328e-9*T^3 + 0.02632e-12*T^4)
      * 53.350/778.169

cpw = (4.070 - 0.616e-3*T + 1.281e-6*T^2 - 0.508e-9*T^3 + 0.0769e-12*T^4)
      * 85.80344253/778.169
```

Mixture properties should be mass-weighted, not mole-weighted:

```
cp = (1 - q)*cpa + q*cpw
cv = cp - R/778.169
```

The source tool weights by mole fraction, which overstates the vapor contribution.
Use mass fraction and note the correction. This is an advanced-panel-only difference.

Entropy, if kept:

```
s_da = cpa(Tdb)*ln((Tdb + 459.67)/459.67)
s_v  = 2.3298 - cpw(Tdb)*ln((Tdb + 459.67)/459.67)
s    = s_da + W*s_v
```

The 2.3298 reference constant is arbitrary but consistent. Label the reference state.

Approved advanced list: density (core), degree of saturation, specific humidity,
absolute humidity, mole fraction water, molecular weight, gas constant, internal
energy, sensible enthalpy, latent enthalpy, isentropic exponent, speed of sound, and
entropy. Virtual temperature is intentionally excluded: it is not a chart property and
is not needed for the exam.

### 7.8 Rounding for display

| Quantity | Decimals | Example |
|---|---|---|
| Dry bulb, wet bulb, dew point | 1 | 75.0 F |
| Relative humidity | 0 | 50% |
| Humidity ratio, lb/lb | 4 | 0.0096 |
| Humidity ratio, gr/lb | 0 or 1 | 67 gr/lb |
| Enthalpy | 2 | 28.53 Btu/lb |
| Specific volume | 2 | 14.25 ft^3/lb |
| Density | 4 | 0.0709 lb/ft^3 |
| Advanced properties | 2 to 4, by quantity | |

Internal values keep full precision. The table shows rounded values; hovering a cell
shows the unrounded value in a tooltip. Chart deltas use rounded display values but
are computed from full precision.

## 8. Chart

### 8.1 Geometry and ranges

Standard window:

- x: dry bulb, 20 to 110 F default.
- y: humidity ratio, 0 to 0.030 lb/lb default.
- Right axis only: humidity ratio in lb/lb at 0.002 increments, with a grains-per-pound
  scale outside it (0 to 210 gr/lb). No left humidity axis.
- Minor grid every 1 F and 0.001 lb/lb; major grid every 10 F and 0.005 lb/lb.
  Minor tick marks on the bottom and right axes. This is denser than a standard web
  chart and matches the reference-handbook look.

Range toggles, independent checkboxes:

- Low end: x min -20 F.
- High end: x max 150 F.
- Four windows: default, low only, high only, both. No humidity-range toggle in v1;
  y stays 0 to 0.030 lb/lb.

The enthalpy scale is dynamic. In the low window it starts at 0 Btu/lb; in the standard
and high windows it starts around 10. Above the end of the slanted scale, higher
enthalpy lines enter from the top edge and are labelled there (h=55, 60, ...). This
keeps the high-temperature region covered.

The chart does not auto-fit points outside the selected window; those points are flagged
"off chart" in the table. Manual axis limits are post-v1. When the saturation curve
leaves the top of the window, clip it at the boundary; do not draw outside the plot area.

At pressures where boiling point falls inside the window, the saturation curve ends
at the boiling dry bulb (pws = p). Points above that are invalid and flagged.

The high-end toggle stops at 150 F (confirmed). Revisit after classroom use.

### 8.2 Line families and label placement

Reference layout: ASHRAE Psychrometric Chart No. 1, as reproduced in the NCEES PE
Mechanical Reference Handbook 2.0, page 376. Match the label positions, not the
skewed parallelogram boundary.

Draw in this order, back to front:

1. Minor grid: dry bulb verticals every 1 F, humidity horizontals every 0.001 lb/lb.
2. Major grid: dry bulb verticals every 10 F, humidity horizontals every 0.005 lb/lb.
3. Relative humidity curves at 10, 20, 30, 40, 50, 60, 70, 80, 90, 100%.
4. Wet bulb lines every 5 F across the window.
5. Enthalpy lines: minor every 1 Btu/lb, major every 5 Btu/lb.
6. Specific volume lines every 0.5 ft^3/lb, dashed.
7. Saturation curve, heavier, with the ice branch below 32 F.
8. Points, labels, connectors, annotations.

Dry-bulb lines are exactly vertical, as on ASHRAE Chart No. 1. They are not skewed.

Right axis:

- Humidity ratio in lb/lb, labels every 0.002, minor ticks every 0.0005.
- Grains-per-pound scale outside it, labels every 20 gr, with its own short ticks.
- Horizontal axis ticks extend into the margin close to the lb/lb numbers. Longer ticks
  at 0.002, medium at 0.001, short at 0.0005.

Label placement:

- Relative humidity: label every 10% (10 through 90, plus 100). Labels 10 through 50
  sit at the right edge; 60 through 100 sit on their curves near the top of the chart.
  All labels rotate parallel to the curve they describe.
- Wet bulb: minor ticks every 1 F on the saturation curve, labels every 5 F placed just
  outside the curve, rotated parallel to the wet-bulb line they describe. This is the
  saturation-temperature scale and doubles as the wet-bulb scale.
- Enthalpy: 1 Btu minor lines and 5 Btu major lines. The slanted scale starts at 0 Btu/lb
  in the low window and around 10 in the standard/high windows, with minor ticks every
  1 Btu/lb and labels every 5 rotated parallel to the enthalpy lines. Above the end of
  the slanted scale, higher lines enter from the top edge and are labelled h=55, 60,
  ... along the top. The legend carries the units.
- Specific volume: label only 13.0 and 14.0 at their exits, prefixed "v=", rotated
  parallel to the volume line.
- Saturation: label "100%" at its top exit.
- Use the MPEP palette but keep the chart mostly monochrome: slate family lines, navy
  saturation curve, red points. Distinguish families by position and line style, not
  color alone.

Line equations:

```
RH curve:       W(T) = 0.621945*phi*pws(T) / (p - phi*pws(T))
Wet bulb Twb:   W(T) = ((1093 - 0.556*Twb)*Ws(Twb) - 0.240*(T - Twb))
                       / (1093 + 0.444*T - Twb)
Enthalpy h:     W(T) = (h - 0.240*T) / (1061.06 + 0.444*T)
Volume v:       W(T) = (v*p / (0.370486*(T + 459.67)) - 1) / 1.607858
```

Curves are sampled at fine intervals (about 1 F, plus extra points near the
saturation boundary) and drawn as SVG paths. Recompute on pressure change, debounced
by about 100 ms.

### 8.3 Points and connectors

Point marker: filled circle, 6 px, with a 1 px white outline. Selected point gets a
ring. Color follows the MPEP palette; do not rely on color alone, use labels.

Default labels: A through H for the 8 allowed points. Editable, up to 12 characters.
Labels sit up and right
of the marker with collision avoidance: try up-right, up-left, down-right, down-left.

Connector: straight line between two plotted points, 2 px, with an arrowhead at the
"to" point. Do not put a delta callout on the chart; keep the chart to points, labels,
and the connector. Show the deltas in the Connectors card:

```
A -> B   delta T = -12.0 F   delta W = -0.0021 lb/lb   delta h = -5.42 Btu/lb
```

Direction is from the first selected point to the second. Provide a swap control.
Deltas are per pound of dry air. A note in the UI says process direction on a real
system also depends on mass flow.

Implemented in P3a: the Connectors card has From/To selects, Add, and a list of
segments with swap and remove controls. The chart draws every active segment; deltas
are per segment. Segments are pruned when an endpoint is deleted or unplotted.

Dashed process paths are phase 2. Specific-volume lines are dashed in v1 to separate
them from the other families.

### 8.4 Click to place

Clicking empty chart space:

1. Convert pixel to db and W using the current axes.
2. Snap db to the nearest 1 F and W to the nearest 0.0002 lb/lb (about 1.4 gr/lb).
3. Create a new row with basis = humidity ratio, db and W snapped.
4. Plot it and select it for editing.

Clicking a point selects it. Clicking above the saturation curve does not create a
point; the editor shows a short error. Dragging is not enabled in v1; the student edits
the table to move a point, which matches the "fully defined state" workflow.

The snap grid is a visual aid only; outputs are always computed from the snapped values
shown in the table.

### 8.5 Cursor readout

A full constant-property crosshair follows the pointer inside the plot area. For the
state under the cursor, draw:

- Dry bulb: vertical red dashed line.
- Humidity ratio and dew point: horizontal red dashed line, with a small marker where
  it meets the saturation curve at the dew point.
- Wet bulb: diagonal dashed line from the saturation curve through the cursor.
- Enthalpy: diagonal dashed line from the cursor back to the slanted enthalpy scale.
- Specific volume: steep dashed line through the cursor.
- Relative humidity: curved dashed line through the cursor.

Use distinct muted colors and 4-3 dashes so the overlay reads against the static chart.
The nearest plotted point may be highlighted later; not required in v1. A compact
tooltip near the cursor shows:

- Dry bulb at the cursor, 1 decimal.
- Humidity ratio, 4 decimals and grains.
- Relative humidity at that location, 1%. Above the saturation curve, show "above
  saturation" instead of a value over 100%.
- Wet bulb at that location, 1 decimal.
- Dew point at that location, 1 decimal.
- Enthalpy, 1 decimal.
- Specific volume, 2 decimals.

The tooltip flips to the other side of the cursor near the right or bottom edge. The
crosshair and tooltip are hidden while printing or exporting.

### 8.6 Annotations

Students can add:

- A free-text note attached to a point (shown as a callout, included in print and PNG).
- A free-text note at a chart location, with an optional leader line.

Annotations are editable and deletable. No rich text, no arrows beyond the leader.
They are deferred beyond v1; point labels are editable in P2, but free-text notes and
chart callouts are not built yet.

## 9. Data model

```js
ChartSettings {
  pressureMode: 'elevation' | 'psia' | 'inhg',
  pressureValue: number,
  xMin, xMax, yMin, yMax: number,
  extendLow, extendHigh: boolean
}

StatePoint {
  id: string,
  label: string,
  basis: 'rh' | 'wb' | 'dp' | 'w',
  db: number,
  value: number,
  plotted: boolean,
  error: string,
  computed: { wb, dp, rh, w, h, v, rho, mu, advanced... }
}

Segment {
  id: string,
  fromId: string,
  toId: string
}

Annotation {
  id: string,
  text: string,
  pointId: string | null,
  x: number | null,
  y: number | null
}
```

Sequential relabeling: after deleting a point, if every remaining label is a single
letter A-H, relabel them A, B, C, ... in list order. Custom labels are preserved and
disable automatic relabeling. Deleting a point also removes its connectors.

No persistence in v1. Reloading the page resets to defaults.

## 10. Visual design and branding

Source: live mechanicalpeexamprep.com.

- Logo: `https://mechanicalpeexamprep.com/wp-content/uploads/2025/01/cropped-MPEP-logo360x62.png`
  (300 x 62). Use locally in the final file with a text fallback if the image fails.
- Navy: `#203364` for header, headings, primary text.
- Red: `#dd2743` for the primary action, selected point, and accents.
- White: `#ffffff`; light panel: `#f5f5f5`; borders: `#dedede`; muted text: `#69727d`.
- Type: Poppins for body, Oswald for headings, matching the site. Use a system
  sans-serif fallback (`Segoe UI, Arial, sans-serif`) so the page still works offline.
- Buttons: solid navy primary, red for the calculate/add action; 4-6 px radius.
- No drop shadows beyond a subtle card edge. Keep it flat and technical.

Header:

```
[MPEP logo]   Psychrometric Chart & Calculator        [Print] [Export PNG] [Explore MPEP courses]
```

No subtitle, no "free tool" badge, no URL, no footer. The chart metadata line carries
"Sea level - 14.696 psia - I-P units" at the bottom of the chart card. The header CTA
links to `https://mechanicalpeexamprep.com/courses/`. No email capture, no popups, no cookies.

## 11. Layout

- Desktop target: 1366 x 768 and up. Minimum supported width: 1100 px.
- Two columns: chart fills the remaining width, controls in a fixed 440 px panel. Chart
  aspect ratio is about 1.25:1 (1000 x 800 viewBox). Chart width is capped by the
  available viewport height (`(100vh - 120px) * 1.25`), and the work area centers when
  the screen is wider than that cap.
- Below 1100 px: stack chart above controls, chart full width.
- No horizontal page scroll at 1100 px. Wide tables scroll inside their own container.
- No footer. The page ends after the work area.
- Print: Letter landscape, one page. Chart across the top at full width, then a compact
  strip with pressure, connectors, and the point table. Force a white background and
  hide interactive controls, cursor readout, and buttons.

## 12. Export

### 12.1 Print

- Browser print stylesheet, Letter landscape.
- Page 1: header with logo and title, chart across the top, then a strip with pressure
  summary, connector deltas, and the point table. The metadata line under the chart
  carries pressure, units, and print date. No footer.
- Tested with 8 points and 4 connectors on one Letter-landscape page. The chart uses a
  4.45 in maximum height; the state table and connector list sit below.
- Advanced rows, range card, editor, cursor, and range selectors are hidden in print.

### 12.2 PNG

- Export the chart plus the point table as a single PNG.
- Canvas is 2000 px wide; the chart is drawn from the serialized SVG, then a point table
  and pressure/range/date metadata are added.
- White background, no UI chrome, cursor removed.
- Filename: `mpep-psychrometrics-YYYY-MM-DD.png`.

## 13. Technical approach

- Single self-contained HTML file: inline CSS, inline JS, embedded logo data URI, no
  build step, no frameworks. Only Google Fonts is external at runtime.
- SVG for the chart. It prints crisply and is easy to generate from equations.
- Vanilla JS. No charting library.
- If Google Fonts fails, the tool still works with Segoe UI / Arial fallbacks.
- Target browsers: current Chrome, Edge, Firefox, Safari. No IE.
- All state in memory. Recompute the full chain on every input change; the math is cheap.
- Debounce chart redraws at about 100 ms during typing.
- Numeric self-test runs with `?selftest=1` or `window.MPEPSelfTest()`; see
  `VALIDATION.md`.

## 14. Validation plan

Independent test harness in the page source or a separate test page, not shipped to users.

### 14.1 Reference cases

| Case | Pressure | Input | Expected (approx) |
|---|---|---|---|
| Standard | 14.696 psia | 75 F, 50% RH | W 0.00924, h 28.11, v 13.68 |
| Round trip | 14.696 psia | 75 F, W 0.00924 | RH 50%, Tdp 55.2, Twb 62.6 |
| Altitude | 14.174 psia | 75 F, 50% RH | W 0.00958, v 14.19 |
| Freezing | 14.696 psia | 20 F, 50% RH | ice branch, Tdp about 6.0 F |
| Hot/dry | 14.696 psia | 100 F, 20% RH | W 0.00815, h 33.01 |
| Saturation | 14.696 psia | 60 F, 100% RH | Twb = Tdp = 60 F |
| Zero humidity | 14.696 psia | 70 F, 0% RH | Tdp = -459.67, RH 0 |

Values are placeholders to be filled from the 2025 handbook tables during the build,
then frozen as regression fixtures.

### 14.2 Tolerances against the Dayton tool

The Dayton tool is a sanity check, not the reference, because its pressure conversion
is low by 0.38% and its dew point and wet bulb are iterative fits.

- Dry bulb: exact.
- Wet bulb and dew point: within 0.2 F.
- RH: within 0.5 percentage points.
- W: within 0.5% relative.
- h and v: within 0.5% relative.

Record differences in a `VALIDATION.md` with the case table and the constants used.

### 14.3 Edge cases

- RH exactly 0 and 100.
- Tdb exactly 32 F, and just above/below.
- Tdb at the boiling point for the current pressure.
- Wet bulb equal to dry bulb.
- Dew point equal to dry bulb.
- Pressure at the low and high limits.
- A point outside the chart window but inside the calculation range.
- A humidity ratio at 99.9% of saturation.
- Deleting a point that has connectors.
- Changing pressure with several points plotted.

## 15. Accessibility

- All inputs have visible labels and programmatic labels.
- Keyboard can reach every control; chart points are selectable from the table.
- Contrast meets WCAG AA. Line families are distinguishable by position and labels,
  not color alone.
- Status and error messages use `aria-live="polite"`.
- Focus ring is visible and uses the MPEP red.

## 16. Post-v1 roadmap

Ordered by likely value:

1. Shareable link: encode pressure, points, segments, and annotations in the URL hash.
   No server storage, no account.
2. PDF/PNG report with the point table and notes, one click.
3. Local auto-save in `localStorage`, with a "restore last session" prompt.
4. Interactive chart: zoom, pan, drag points, manual axis limits.
5. Process presets: heating, cooling and dehumidification with ADP, humidification,
   adiabatic mixing of two airstreams, with mass balance and coil bypass factor.
6. LMS embed mode for Thinkific lessons.
7. SI toggle with a parallel constant set and a second chart.

## 17. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Chart labels collide at small sizes | Label only major curves; halo text; hide family labels below a width threshold |
| Pressure change makes the chart slow | Debounce, precompute sample arrays, reuse paths |
| Wet bulb solver fails near saturation | Bracket at Tdb, detect saturation first, explicit error |
| Students confuse degree of saturation with RH | Show both, label clearly, explain in the help panel |
| Print layout breaks | Fixed landscape page, shrink chart before table, test in Chrome and Edge |
| Copying the Dayton source | Reimplement from the handbook equations; do not copy its code or comments |
| Branding drifts from the site | Use the live logo and exact hex values; screenshot check against the site header |

## 18. Legal and attribution

The Dayton page's JavaScript is explicitly copyrighted with all rights reserved. Do not
copy, adapt, or translate its source. The equations and constants come from ASHRAE
Handbook of Fundamentals and ANSI/ASHRAE 41.6, which are public technical standards.
Write the implementation from the equations in this spec.

Keep the ASHRAE reference in the spec and repository. The UI does not show a footer or
source note; the small metadata line under the chart carries pressure and units only.

## 19. Acceptance criteria for v1

- A student can enter pressure, dry bulb, and any one of RH, wet bulb, dew point, or W,
  and see all core properties within the stated tolerances.
- The chart draws the saturation curve, RH curves, wet bulb lines, enthalpy lines, and
  volume lines at the entered pressure, and redraws correctly when pressure changes.
- All four range windows work (default, low, high, both), with the enthalpy scale
  adapting and high-enthalpy lines labelled along the top edge.
- Up to 8 points can be added, labeled, edited, plotted, unplotted, and deleted. Lettered
  points relabel sequentially after a delete.
- Any two plotted points can be connected, with deltas that update when either changes.
- Clicking the chart creates a snapped, editable point; clicking a marker selects it.
- Cursor readout works across the plot area.
- Print produces one landscape page with the chart, table, and connector deltas.
- PNG export produces a clean image with no UI chrome.
- The page matches the MPEP header look and uses the live logo.
- All validation fixtures pass, and the edge cases in 14.3 behave as specified.
- No runtime errors in current Chrome, Edge, Firefox, or Safari.

## 20. Open decisions

Resolved: sea-level default, 150 F high-end toggle, 8-point cap, advanced list without
virtual temperature, annotations deferred, 440 px panel, viewport-driven chart size,
low/high range toggles with dynamic enthalpy scale, sequential letter relabeling.

Still open:

1. Page URL and title, and which course pages link to it.
2. Whether to include a short "how to read this chart" help panel in v1.
3. Whether the point cap should rise in phase 2 when process presets arrive.

