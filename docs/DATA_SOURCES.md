# Data sources & lineage

## Primary source
- Publisher: Federal Competitiveness and Statistics Centre (FCSC), UAE.
- Portal: https://uaestat.fcsc.gov.ae/
- Dataset: Foreign Trade - Monthly
- Dataflow: `DF_TRADE_TOT_MTH`, version `5.1.0`.
- Explorer: https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0
- REST endpoint pattern: `https://releaseeuaestat.fcsc.gov.ae/rest/data/FCSA,DF_TRADE_TOT_MTH,5.1.0/.M.......`
- Response format: SDMX-CSV, requested using `Accept: application/vnd.sdmx.data+csv;version=1.0.0`.
- Frequency/unit: monthly / AED, as described by the explorer.

## Refresh and reproducibility
The app retrieves observations at runtime and caches them for one hour. The start period is user-selectable. The filtered extract can be downloaded from the interface. No local observations are generated or substituted when the source is unavailable.

## Interpretation limits
The selected dataflow is aggregate official trade statistics. It must not be described as shipment tracking, container status, vessel AIS, customs declarations or individual consignment records. The dashboard's month-on-month change is descriptive and not causal.
