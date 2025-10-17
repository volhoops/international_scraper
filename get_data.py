from common_imports import *
from data import LEAGUE_MAP
import re
import argparse
import os

# Setting up driver for further use

# def driver_setup():
#     chrome_options = Options()
#     chrome_options.page_load_strategy = 'none'
#     chrome_options.add_argument("--no-sandbox")
#     chrome_options.add_argument("--disable-dev-shm-usage")
#     service = Service(ChromeDriverManager().install())
#     driver = webdriver.Chrome(service=service, options=chrome_options)

#     return driver

def driver_setup():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")              # consistent headless
    chrome_options.add_argument("--window-size=1920,1080")     # ensure pagination is visible
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.page_load_strategy = 'normal'               # more predictable
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(60)
    return driver

def parse_table(driver, player_dict, league, scraped_names):
    # Getting player table
    player_table = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, 'players')))
    tbody = player_table.find_element(By.CSS_SELECTOR, 'tbody')

    header_ths = player_table.find_elements(By.CSS_SELECTOR, "tr.TD_result_header th")
    headers = []
    for th in header_ths:
        txt = th.text.strip()  # handles the <a> inside <th>
        key = txt.lower().replace(" ", "_")  # e.g., "Player Name" -> "player_name"
        headers.append(key)
    print(headers)

    for player_row in tbody.find_elements(By.CSS_SELECTOR, 'tr'):
        tds = player_row.find_elements(By.CSS_SELECTOR, 'td')

        a = None
        try:
            a = player_row.find_element(By.TAG_NAME, 'a')
        except Exception:
            pass

        try:
            player_name = a.text
        except AttributeError:
            continue

        # collect all column values for this row
        columns = [td.text.strip() for td in tds]

        row_dict = dict(zip(headers, columns))

        # Gets current player count from dict, assigns key to the player to differentiate
        count = scraped_names.get(player_name, 0)
        key_name = player_name if count == 0 else f'{player_name}_{count}'
        scraped_names[player_name] = count + 1

        # Add player_name and intl_league explicitly too
        row_dict["player_name"] = key_name
        row_dict["intl_league"] = f'{league.replace(" ", "_")}'
        row_dict['league'] = league
        row_dict['player_name_original'] = player_name

        # Store under player_name
        player_dict[key_name] = row_dict

        print(f'{player_name} scraped.')
    
    return player_dict, scraped_names

# Getting league info
def get_league(league):
    league_info = LEAGUE_MAP[league]

    # This will return None if no league exists
    league_name = league_info.get('league')

    country = league_info.get('country')
    region = league_info.get('region')

    return country, region, league_name


def get_players(year, league):

    country, region, league_name = get_league(league)

    player_dict = {}

    driver = driver_setup()

    url = f"https://www.{region}basket.com/{country}/basketball-Players.aspx?Year={year}"
    print(url)

    driver.get(url)

    # time.sleep(10)

    # Click league drop down to select proper league
    league_drop_down = Select(WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "League"))
    ))

    # time.sleep(10)

    if league_name:
        league_drop_down.select_by_value(f"{league_name}")
    else:
        # Selects all players if league not specified
        league_drop_down.select_by_index(0)
        # try:
        #     league_drop_down.select_by_index(1)
        # except NoSuchElementException as e:
        #     league_drop_down.select_by_index(0)

    # Click more players drop down
    player_num_drop_down = Select(WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.ID, 'Paging'))))
    player_num_drop_down.select_by_value('100')

    # time.sleep(10)

    # Getting number of players on the page
    cell = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//td[contains(., 'Showing') and contains(., 'Players')]")
        )
    )
    text = cell.text.strip()
    league_total_players = re.findall(r"\d+", text)[-1]
    print(league_total_players)

    # Keeping track of scraped names
    scraped_names = {}

    done_scraping = True
    while done_scraping:
        player_dict, scraped_names = parse_table(driver, player_dict, league, scraped_names)

        try:
            more_players = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Next >>')]")))
            more_players.click()
        except Exception:
            done_scraping = False

    driver.quit()

    return player_dict, league_total_players


if __name__ == '__main__':
    # if len(sys.argv) > 1:
    #     league = str(sys.argv[1])
    #     year = str(sys.argv[2])

    # Using argument parser
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, help="Enter year")
    parser.add_argument("--output_csv", action="store_true", help="Enter whether output csv is necessary")
    args = parser.parse_args()
    
    output_csv = str(args.output_csv) == "True"
    print(output_csv)

    # league df list
    league_dfs = []

    # Scraping all league information
    for i, league in enumerate(list(LEAGUE_MAP.keys())):

        league_index = list(LEAGUE_MAP.keys()).index(league)
        print(f'league index: {league_index}')
        year = int(args.year)
        league_scrape = True
        while league_scrape:
            player_dict, league_total = get_players(year, league)
            # print(player_dict)
            print(len(player_dict))
            print(league_total)
            if len(player_dict) >= (int(league_total) - 2):
                league_scrape = False
            else:
                print(f'Not done scraping {league}, retrying...')
                continue

        player_df = pd.DataFrame.from_dict(player_dict, orient='index')
        player_df.reset_index(drop=True, inplace=True)
        league_dfs.append(player_df)

        # Makes output dir if it does not exist
        os.makedirs("output", exist_ok=True)

        if output_csv:
            if len(player_df) == 0:
                player_df.to_csv(f'output/CHECK_LEAGUE_{league.replace(" ", "_")}_players.csv', index = False)
            else:
                player_df.to_csv(f'output/{league.replace(" ", "_")}_players.csv', index = False)
    
    # Outputs league dfs output_csv is false
    if not output_csv:
        final_league_df = pd.concat(league_dfs, ignore_index=True)
        final_league_df.to_csv('output/final_leagues.csv', index = False)

        # break

        # print(player_df.tail())
    

    



    