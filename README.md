# Project Name

This repository contains code to scrape league and player data.

## How to Run

First download necessary dependencies:
```bash
pip install -r requirements.txt
```
Use pip or pip3 as required.

The main entry point is `get_data.py`. Run it with Python:

```bash
python get_data.py --year --output_csv
```
Use python or python3 as needed.

Use --output_csv flag to output csv if needed.

Leave --output_csv flag out if no csv output is needed, in that case output will be df and final csv with all leagues combined. Include --output_csv to have csv output for each league.

Example of running code for year 2025 with no output csvs for each league:

```bash
python get_data.py --year 2025
```


