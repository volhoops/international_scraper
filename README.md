# Project Name

This repository contains code to scrape league and player data.

## How to Run

The main entry point is `get_data.py`. Run it with Python 3:

```bash
python get_data.py --year --output_csv
```

Use --output_csv flag to output csv if needed. 

Leave --output_csv flag out if no csv output is needed, in that case output will be df and final csv with all leagues combined.

Example of running code for year 2025 with no output csvs for each league:

```bash
python get_data.py --year 2025
```


