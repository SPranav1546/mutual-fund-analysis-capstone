# Day 1 - Data Quality Summary

## Dataset Overview

- Fund Master records: 40
- NAV History records: 46000
- Unique Fund Master AMFI codes: 40
- Unique NAV History AMFI codes: 40

## AMFI Code Validation

- Missing AMFI codes: 0
- Extra NAV codes: 0
- AMFI code coverage: 100.00%

### Missing Codes

[]

### Additional NAV Codes

[]

## Data Quality Checks

- Duplicate Fund Master codes: 0
- Duplicate NAV records: 0
- Invalid NAV values: 0

## API Metadata Discrepancies

- AMFI 125497: Fund house mismatch
- AMFI 119018: Code absent from Fund Master

## Important Observation

AMFI code 125497 is identified as HDFC Top 100 Direct in the supplied Fund Master, but mfapi.in returned SBI Small Cap Fund - Direct Plan - Growth.

The discrepancy must be investigated and preserved in the project documentation. Neither source has been modified.