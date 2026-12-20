# Executed SQL KPI Results — Senior Living Operations (FY 2025)

> Automatically generated from `sql/analytics.sql` against `data/senior_living_ops.db` (12 US communities, 1,691 resident stays, 1,019 clinical incidents).

## Q1: Executive Facility Occupancy, RevPOR (Revenue per Occupied Bed-Day) & Denial Rate (2025 FY)

| facility_id | facility_name | state | region | licensed_beds | current_census | point_in_time_occ_pct | fy25_bed_day_occ_pct | rev_per_occupied_day_usd | annual_revenue_usd | avg_nhppd | avg_denial_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 101 | Sunrise Harbor Senior Living | CA | Pacific | 140 | 129 | 92.1 | 87.8 | 257.3 | 11547191.36 | 4.1 | 5.49 |
| 110 | Palm Coast Assisted Living | FL | Southeast | 135 | 123 | 91.1 | 84.9 | 268.62 | 11237877.09 | 3.77 | 4.55 |
| 103 | Lone Star Memory & Care | TX | South | 130 | 112 | 86.2 | 81.8 | 253.52 | 9843050.16 | 3.9 | 5.42 |
| 107 | Redwood Meadows Senior Living | CA | Pacific | 125 | 112 | 89.6 | 80.9 | 261.08 | 9632865.5 | 4.08 | 5.17 |
| 102 | Cascade Pines Assisted Living | WA | Pacific | 110 | 98 | 89.1 | 80.4 | 273.04 | 8808713.76 | 4.09 | 4.7 |
| 104 | Biscayne Bay Senior Community | FL | Southeast | 150 | 140 | 93.3 | 79.6 | 267.59 | 11665908.27 | 4.05 | 3.91 |
| 108 | Puget Sound Care Center | WA | Pacific | 95 | 78 | 82.1 | 77.3 | 255.83 | 6860243.18 | 3.86 | 4.34 |
| 112 | Sedona Ridge Memory Care | AZ | Southwest | 85 | 72 | 84.7 | 76.1 | 267.48 | 6315103.44 | 4.16 | 4.63 |
| 106 | Sonoran Vista Senior Care | AZ | Southwest | 100 | 84 | 84.0 | 74.8 | 271.58 | 7409849.56 | 3.95 | 5.08 |
| 109 | Hill Country Senior Residence | TX | South | 115 | 100 | 87.0 | 74.4 | 241.17 | 7534040.25 | 4.05 | 4.27 |
| 105 | Hudson Valley Manor | NY | Northeast | 120 | 106 | 88.3 | 73.7 | 263.23 | 8495907.17 | 3.97 | 5.08 |
| 111 | Finger Lakes Senior Gardens | NY | Northeast | 90 | 71 | 78.9 | 69.0 | 257.71 | 5842322.36 | 4.19 | 5.11 |

## Q2: Clinical Safety Incident Rate per 1,000 Occupied Resident-Days & Hospital Transfer %

| facility_name | state | total_incidents | high_sev_incidents | incidents_per_1000_bed_days | hospital_transfer_rate_pct | avg_resolution_hrs |
| --- | --- | --- | --- | --- | --- | --- |
| Cascade Pines Assisted Living | WA | 103 | 18 | 3.19 | 28.2 | 15.1 |
| Biscayne Bay Senior Community | FL | 138 | 27 | 3.17 | 17.4 | 15.7 |
| Finger Lakes Senior Gardens | NY | 70 | 11 | 3.09 | 15.7 | 16.7 |
| Puget Sound Care Center | WA | 72 | 12 | 2.68 | 18.1 | 15.4 |
| Sunrise Harbor Senior Living | CA | 120 | 20 | 2.67 | 25.0 | 16.2 |
| Lone Star Memory & Care | TX | 93 | 18 | 2.4 | 21.5 | 16.2 |
| Hill Country Senior Residence | TX | 74 | 18 | 2.37 | 24.3 | 14.8 |
| Sedona Ridge Memory Care | AZ | 56 | 16 | 2.37 | 30.4 | 16.4 |
| Sonoran Vista Senior Care | AZ | 61 | 7 | 2.24 | 18.0 | 15.0 |
| Hudson Valley Manor | NY | 72 | 13 | 2.23 | 11.1 | 16.4 |
| Palm Coast Assisted Living | FL | 86 | 21 | 2.06 | 20.9 | 18.3 |
| Redwood Meadows Senior Living | CA | 74 | 10 | 2.01 | 25.7 | 14.7 |

## Q3: Monthly Clinical Incident Trend, Running YTD Total & MoM % Change (Window Functions)

| year_month | incidents | high_severity | transfers | ytd_running_incidents | mom_delta | mom_change_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 2025-01 | 99 | 17 | 21 | 99 |  |  |
| 2025-02 | 62 | 13 | 14 | 161 | -37.0 | -37.4 |
| 2025-03 | 78 | 13 | 16 | 239 | 16.0 | 25.8 |
| 2025-04 | 58 | 14 | 12 | 297 | -20.0 | -25.6 |
| 2025-05 | 66 | 11 | 19 | 363 | 8.0 | 13.8 |
| 2025-06 | 67 | 11 | 14 | 430 | 1.0 | 1.5 |
| 2025-07 | 94 | 17 | 21 | 524 | 27.0 | 40.3 |
| 2025-08 | 86 | 17 | 16 | 610 | -8.0 | -8.5 |
| 2025-09 | 93 | 12 | 20 | 703 | 7.0 | 8.1 |
| 2025-10 | 103 | 20 | 18 | 806 | 10.0 | 10.8 |
| 2025-11 | 109 | 29 | 28 | 915 | 6.0 | 5.8 |
| 2025-12 | 104 | 17 | 19 | 1019 | -5.0 | -4.6 |

## Q4: Regional Benchmarking — Rank Facilities by High-Severity Incidents Within Region

| region | facility_name | state | high_sev_count | regional_risk_rank |
| --- | --- | --- | --- | --- |
| Northeast | Hudson Valley Manor | NY | 13 | 1 |
| Northeast | Finger Lakes Senior Gardens | NY | 11 | 2 |
| Pacific | Sunrise Harbor Senior Living | CA | 20 | 1 |
| Pacific | Cascade Pines Assisted Living | WA | 18 | 2 |
| South | Hill Country Senior Residence | TX | 18 | 1 |
| South | Lone Star Memory & Care | TX | 18 | 1 |
| Southeast | Biscayne Bay Senior Community | FL | 27 | 1 |
| Southeast | Palm Coast Assisted Living | FL | 21 | 2 |
| Southwest | Sedona Ridge Memory Care | AZ | 16 | 1 |
| Southwest | Sonoran Vista Senior Care | AZ | 7 | 2 |

## Q5: Care-Level & Payer-Mix Cohort Analysis (Length of Stay, Acuity & Daily Rate)

| care_level | primary_payer | resident_stays | avg_acuity | avg_daily_rate_usd | avg_discharged_los_days |
| --- | --- | --- | --- | --- | --- |
| Assisted Living | Private Pay | 314 | 2.99 | 240.43 | 151.2 |
| Assisted Living | Medicare | 151 | 3.01 | 240.14 | 170.6 |
| Assisted Living | Medicaid | 145 | 3.19 | 242.4 | 158.8 |
| Assisted Living | LTC Insurance | 80 | 3.05 | 240.17 | 162.3 |
| Independent Living | Private Pay | 211 | 2.94 | 169.35 | 161.5 |
| Independent Living | Medicare | 90 | 3.02 | 169.08 | 164.5 |
| Independent Living | Medicaid | 90 | 2.9 | 169.3 | 159.5 |
| Independent Living | LTC Insurance | 47 | 2.96 | 166.89 | 169.9 |
| Memory Care | Private Pay | 169 | 3.65 | 317.93 | 159.0 |
| Memory Care | Medicare | 100 | 3.59 | 320.59 | 163.9 |
| Memory Care | Medicaid | 61 | 3.75 | 319.67 | 123.2 |
| Memory Care | LTC Insurance | 31 | 3.69 | 318.07 | 146.1 |
| Skilled Nursing | Private Pay | 86 | 3.6 | 427.98 | 152.2 |
| Skilled Nursing | Medicare | 49 | 3.74 | 429.27 | 159.2 |
| Skilled Nursing | Medicaid | 43 | 3.62 | 427.77 | 140.2 |
| Skilled Nursing | LTC Insurance | 24 | 3.57 | 434.18 | 185.6 |

## Q6: Shift-Window & Incident-Type Operational Troubleshooting Matrix

| incident_type | shift_window | incident_count | high_sev_count | transfer_pct | avg_resolution_hrs |
| --- | --- | --- | --- | --- | --- |
| Elopement Risk | Evening (15:00-23:00) | 24 | 2 | 4.2 | 14.2 |
| Elopement Risk | Day (07:00-15:00) | 21 | 4 | 19.0 | 12.6 |
| Elopement Risk | Night (23:00-07:00) | 16 | 3 | 18.8 | 11.3 |
| Fall | Day (07:00-15:00) | 161 | 28 | 5.6 | 16.6 |
| Fall | Evening (15:00-23:00) | 151 | 39 | 12.6 | 16.5 |
| Fall | Night (23:00-07:00) | 98 | 18 | 9.2 | 15.6 |
| Hospital Readmission (30d) | Day (07:00-15:00) | 54 | 12 | 100.0 | 17.3 |
| Hospital Readmission (30d) | Night (23:00-07:00) | 46 | 8 | 100.0 | 13.8 |
| Hospital Readmission (30d) | Evening (15:00-23:00) | 45 | 11 | 100.0 | 18.4 |
| Medication Error | Day (07:00-15:00) | 93 | 19 | 7.5 | 16.7 |
| Medication Error | Evening (15:00-23:00) | 87 | 15 | 8.0 | 15.5 |
| Medication Error | Night (23:00-07:00) | 72 | 11 | 4.2 | 15.2 |
| Skin Integrity | Evening (15:00-23:00) | 53 | 10 | 9.4 | 18.4 |
| Skin Integrity | Day (07:00-15:00) | 53 | 3 | 3.8 | 12.5 |
| Skin Integrity | Night (23:00-07:00) | 45 | 8 | 8.9 | 15.7 |
