# India Regions Under the Köppen Classification

The repository divides India into seven Köppen-based regional folders. These are regional buckets rather than strict state boundaries, so a state may appear in more than one climate class.

| Folder | Köppen class | Main regions covered | States/UTs represented or intended |
|---|---|---|---|
| `IN_BWH_HOT_DESERT` | BWh — hot desert | Thar Desert, western Rajasthan and Kachchh | Rajasthan, Gujarat |
| `IN_BSH_SEMI_ARID` | BSh — hot semi-arid | Semi-arid western, central and peninsular India; Krishna Basin | Rajasthan, Gujarat, Haryana, Punjab, Maharashtra, Madhya Pradesh, Karnataka, Telangana, Andhra Pradesh, Tamil Nadu |
| `IN_CWA_HUMID_SUBTROPICAL` | Cwa — humid subtropical, dry winter | Northern and north-central plains; Indo-Gangetic region | Punjab, Haryana, Delhi, Uttar Pradesh, Bihar, Jharkhand, West Bengal, Madhya Pradesh and Rajasthan margins |
| `IN_AW_TROPICAL_SAVANNA` | Aw — tropical savanna | Central India and peninsular monsoon margins | Madhya Pradesh, Chhattisgarh, Maharashtra, Telangana, interior Andhra Pradesh, Karnataka, Odisha and Tamil Nadu; transitional areas of Gujarat and Rajasthan |
| `IN_AM_TROPICAL_MONSOON` | Am — tropical monsoon | Western Ghats, south peninsular India and the humid west-coast belt | Kerala, coastal Karnataka, Goa, Konkan Maharashtra, and parts of Tamil Nadu and coastal Andhra Pradesh |
| `IN_CWB_CWC_HIGHLAND` | Cwb/Cwc — subtropical highland | Himalayan foothills, western/eastern Himalaya and mountain valleys | Jammu & Kashmir, Himachal Pradesh, Uttarakhand, Sikkim, Arunachal Pradesh, hill areas of West Bengal and northeastern states |
| `IN_D_ET_HIGH_HIMALAYA` | D*, ET, EF — cold/high-Himalaya climates | High-altitude Himalaya, especially Ladakh and Trans-Himalayan areas | Ladakh, high Himachal Pradesh, high Uttarakhand, high Jammu & Kashmir and selected high-elevation Himalayan areas |

## Current implementation status

### Indexed and query-ready

- `IN_BSH_SEMI_ARID`
- `IN_CWA_HUMID_SUBTROPICAL`

### Literature/workbook prepared; graph indexing pending

- `IN_AM_TROPICAL_MONSOON`
- `IN_AW_TROPICAL_SAVANNA`
- `IN_BWH_HOT_DESERT`
- `IN_CWB_CWC_HIGHLAND`
- `IN_D_ET_HIGH_HIMALAYA`

## Important limitation

The repository currently stores regional descriptions and literature coverage, not a definitive GIS polygon assigning every Indian district or state to exactly one folder. The state lists above therefore describe the intended coverage and may overlap in climate-transition zones.
