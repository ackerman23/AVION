> **Document control**
>
> Document ID: AVION-DATA-001 | Revision: 0.2 | Status: Baseline / Draft for project review
> Owner: AVION Data/Algorithm Lead | Effective date: 2026-12-04
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# BIRDS EPS Dataset Assessment

## 1. Source identity

| Attribute | Assessment |
|---|---|
| Repository | [BIRDSOpenSource/EPS_dataset](https://github.com/BIRDSOpenSource/EPS_dataset) |
| Source description | On-orbit EPS measurements from four 1U BIRDS CubeSats |
| Repository license | MIT License, copyright 2022 Kyushu Institute of Technology |
| Redistribution | Permitted by the repository MIT license, subject to retaining copyright and permission notice |
| Redistributable data | Public repository data may be redistributed under the MIT license, but AVION shall preserve source attribution and the repository snapshot/commit identifier |
| Repository revision observed | Main branch commit `67ad4435c5329abde65afc16e30d725cd5f2653c` at initial observation |
| Publication reference | “On-orbit electrical power system dataset of 1U CubeSat constellation” PDF included in the repository |
| Repository creators named in README | Adolfo Jara and Pooja Lepcha |

## 2. Collection and sampling

The README describes four satellites: UGUISU, RAAVANA, NEPALISAT, and TSURU.
It reports 90-second nominal sampling and 10-second fast-sampling mode. Values are
downloaded from onboard memory through ground-station operations.

Recomputed from the pinned workbooks, the `Time Stamp` step inside each sheet is a
constant 5 s for UGUISU, RAAVANA and NEPALISAT. TSURU is mostly 10 s, but some sheets
step 6.6-7 s, 10.6 s or 11.3 s. The README sampling statement therefore does not
describe the workbook steps and must not be used as the time base.

The repository publication and README describe raw and engineering-scale fields:
panel and battery voltage, current, and temperature. Each satellite workbook contains
37 columns, including one timestamp plus raw and converted values.

## 3. Field inventory

| Fields | Units or scale | Notes |
|---|---|---|
| `Time Stamp` | Dataset-relative numeric seconds | The observed workbooks use 0-based sequence/time values; absolute UTC is not present |
| `Tpy`, `Tpx`, `Tmz`, `Tmx`, `Tpz` | Raw plus Celsius | Five-panel temperatures |
| `Vpy`, `Vpx`, `Vmz`, `Vmx`, `Vpz` | Raw plus mV | Five-panel voltages |
| `Ipy`, `Ipx`, `Imz`, `Imx`, `Ipz` | Raw plus mA | Five-panel currents |
| `Vbat` | Raw plus volts in one workbook convention; README-level voltage units are not consistently documented | Battery voltage |
| `Ibatt` | Raw plus mA | Battery current |
| `Tbatt` | Raw plus Celsius | Battery temperature |

Raw hex-like strings in some fields are converted to numeric fields in the workbook.
No single mission packet/MDB/XTCE schema is supplied.

## 4. Satellite and period inventory

| Satellite | Workbook sheets inspected | Approximate data rows per sheet |
|---|---|---|
| UGUISU | 23 Oct 2020; 13 Feb 2021; 10 Apr 2021 | 1079; 1080; 1111 |
| RAAVANA | 13 Feb 2021; 11 Mar 2021 | 1079; 1080 |
| NEPALISAT | 9 Nov 2020; 25 Nov 2020; 10 Apr 2021 | 1080; 880; 1080 |
| TSURU | 42 dated/test sheets | From 179 to 1516 rows per sheet |

Recomputed blank counts (openpyxl, all columns of every data row, header excluded):

- NEPALISAT and RAAVANA: no blank cells in any sheet.
- UGUISU: no blank cells in `23 October 2020` and `13 Feb 2021`; `10 April 2021` has
  10 blank cells across its 1,111 rows.
- TSURU: 42 sheets. 14 have blank cells, from 1 to 14,241. The largest are
  `August 26` (14,241 across 1,516 rows) and `November 16` (536 across 1,131 rows).
  An earlier figure of 24,267 for `August 26` could not be reproduced.

This is workbook-level missingness only, not a calibration or sensor-validity analysis.

## 5. Suitability and limitations

Suitable for:

- EPS parameter, unit, missingness, and replay exploratory work.
- Nominal/abnormal signal characterization.
- Physics residual pilot work using documented and independently reviewed relationships.
- Synthetic fault injection and detector benchmark development.
- Cross-satellite robustness and data-quality experiments.

Not sufficient alone for confirmed fault-ground-truth claims:

- No independent, complete event log with onset, end, cause, and severity for every
  recorded anomaly is established by the repository README.
- The README states that two satellites showed a panel failure, but it does not provide
  an independently reviewed, per-record fault label for all observations.
- Timestamp values appear relative rather than absolute UTC and require traceable
  reconstruction from the repository/publication context.
- Sampling mode, clock discontinuities, calibration revisions, raw/converted field
  semantics, and sensor validity are not fully represented by one canonical schema.
- No mission database, XTCE, CCSDS/PUS profile, or data-quality provenance is supplied.
- “Nominal” values cannot be inferred simply from the absence of a missing or obvious
  outlier value.

## 6. Decisions proposed for owner approval

These are proposals. They are not accepted until the Project Owner approves them.

**P1 Time semantics.** Store the source `Time Stamp` as `relative_seconds` with the
sheet name and row number. Do not invent UTC. Absolute time stays `unresolved` until
publication evidence supports it. WP-1.1 (#9) must let an observation carry either an
absolute time or a relative offset plus a source-epoch reference.

**P2 Labeling protocol.** The dataset has no per-record fault labels, so no detection
accuracy claim is allowed on it. Permitted uses: quality inspection, replay, and
evidence display. Evaluation needs either domain-reviewed labels or clearly marked
synthetic injections, kept separate from observed data, with partitions frozen first.

**P3 Sampling.** Derive the step from each sheet. Do not assume 90 s or 10 s. Record
irregular steps as a quality finding.

## 7. Licensing and attribution

The public repository provides an MIT license. AVION may use and redistribute the
material if the copyright and permission notice is retained, while publication authors
and repository source remain attributed. A legal or export-control review is required
before distribution outside the project if project policy, mission partner terms, or
other source restrictions are later introduced.

## 8. Minimal representative sample

The first reproducible sample shall be:

- One UGUISU sheet, `23 October 2020`.
- A bounded 100-row sequence beginning at workbook row 2.
- Preserved source workbook SHA-256, sheet name, workbook row numbers, and commit ID.
- Data-quality inspection of missing, duplicate, discontinuous, or unchanged timestamps.
- Raw and converted columns retained as distinct evidence fields.

The sample is for implementation and data-contract verification, not performance
validation or confirmed fault detection.

## 9. Full-data workflow

1. Download the repository at an immutable commit or release.
2. Hash every workbook and preserve the repository license and README.
3. Inventory every sheet, header, unit, timestamp span, and blank count.
4. Reconstruct the sheet-to-absolute-time convention from publication evidence or
   mark it unresolved; never silently synthesize UTC.
5. Preserve raw and converted values and their mapping version.
6. Establish domain-reviewed labels or synthetic injections separately from nominal
   observations.
7. Freeze train, calibration, and held-out partitions before detector evaluation.
8. Publish a run manifest with source commit, workbook hashes, sheet selection,
   preprocessing configuration, code revision, and label protocol.

## 10. M0 recommendation

Accept BIRDS as a reference EPS dataset and bounded early-development source.
Defer confirmed fault-ground-truth and operational performance claims until labeling,
time, unit, and sensor-validation evidence are complete.
