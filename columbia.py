import pandas as pd
import time

# Importing necessary selenium components

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import Select


# Setting up driver for further use

def driver_setup():
    chrome_options = Options()
    chrome_options.page_load_strategy = 'none'
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    return driver

def parse_table(driver, player_dict):
    # Getting player table
    player_table = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, 'players')))
    tbody = player_table.find_element(By.CSS_SELECTOR, 'tbody')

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
            break

        team_name = tds[1].text
        league = tds[2].text
        nationality = tds[3].text
        age = tds[4].text
        height = tds[5].text
        pos = tds[6].text

        player_dict[player_name] = {
            "player_name": player_name,
            "intl_league": 'columbian_league',
            "team_name": team_name,
            "league": league,
            "nationality": nationality,
            "age": age,
            "height_cm": height,
            "pos": pos,
        }

        print(f'{player_name} scraped')
    
    return player_dict


def get_players(year):
    player_dict = {}

    driver = driver_setup()

    url = f"https://www.latinbasket.com/Colombia/basketball-Players.aspx?Year={year}"

    driver.get(url)

    # Click league drop down to select proper league
    league_drop_down = Select(WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CLASS_NAME, 'ddlleague'))))
    league_drop_down.select_by_value("LBP")

    # Click more players drop down
    player_num_drop_down = Select(WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.ID, 'Paging'))))
    player_num_drop_down.select_by_value('100')

    done_scraping = True
    while done_scraping:
        player_dict = parse_table(driver, player_dict)

        try:
            more_players = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Next')]")))
            more_players.click()
        except Exception:
            done_scraping = False

    driver.quit()

    return player_dict


if __name__ == '__main__':
    year = input('Enter year for scrape: ')

    player_dict = get_players(year)

    columbian_player_df = pd.DataFrame.from_dict(player_dict, orient='index')
    columbian_player_df.reset_index(drop=True, inplace=True)

    columbian_player_df.to_csv('columbian_players.csv', index = False)

    print(columbian_player_df.tail())



    