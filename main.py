"""
I would like to create a python script that has a csv loaded into it in a single column with web links. I want to loop
through these web pages and save them as a pdf from a webpage. I want the title of each page to be put into the output
along with the date of the article and the news organization it was from

for example, the outputted file would like 10232025_ap_ObamnaSodaFellDowntheStairs
"""

"""
---Packages to download---
pip install pandas
pip install numpy
pip install beautifulsoup4
pip install requests
pip install playwright
playwright install chromium
"""

"""
---Sources used---
https://www.geeksforgeeks.org/python/how-to-get-first-column-of-pandas-dataframe/
https://stackoverflow.com/questions/29314033/drop-rows-containing-empty-cells-from-a-pandas-dataframe
https://www.geeksforgeeks.org/pandas/how-to-convert-pandas-column-to-list/
https://medium.com/@vidvatek/convert-html-to-pdf-in-python-step-by-step-guide-fc4e6d3dbd39
https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/
https://stackoverflow.com/questions/11552320/correct-way-to-pause-a-python-program
"""

#import statements
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
from dateutil import parser
from textwrap import wrap
import requests
from playwright.sync_api import sync_playwright
import time
import os
import re

#("...starting program...")
#print("...reading in csv...")
#Starts the timer to see how long the program takes
start_program = time.time()


def main():
    #Import the news links csv to a dataframe
    try:
        news_links_df = pd.read_csv('news_links_2_archive.csv')
        #print("...csv has successfully loaded...")
    except Exception as e:
        print("...unable to load csv...")

    try:
        #Replaces the empty rows in the first column
        #I had to add a row manually in the file for the header to work I gave up
        news_links_df['links'] = news_links_df['links'].replace('', np.nan)

        #Now this should drop the empty rows
        news_links_df.dropna(subset=['links'], inplace=True)

        #Creating a list of the cleaned first column containing our links
        link_list = news_links_df['links'].values.tolist()
        #print("...links successfully put into list...")
    except Exception as e:
        print("...unable to edit links column...")


    news_url = link_list[0]

    #Gets the web page html I think?
    response = requests.get(news_url)

    #I think this formats the html that was grabbed from the response variable?
    soup = BeautifulSoup(response.text, 'html.parser')

    #print(soup)

    #Sleeps 3 seconds so I don't make the news mad :(
    time.sleep(3)
    #text = soup.get_text(separator="\n", strip=True)
    #Gets title from news source
    #I will have to come back and test this with multiple platforms
    title = soup.find("h1")
    title = title.get_text(strip=True)

    #print(title)

    #print(news_url)

    # Capture both the date AND nearby words
    pattern = re.compile(
        r"(?i)(published|posted|created|updated)?[^0-9A-Za-z]*(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4})"
    )
    date_matches = pattern.findall(str(soup))
    dates = []
    for context, raw_date in date_matches:
        try:
            date_obj = parser.parse(raw_date)
            normalized_date = date_obj.strftime("%m%d%Y")
            dates.append((context.lower() if context else "", normalized_date))
        except:
            pass

    #Choose date based on priority
    priority = ["published", "posted", "created", "updated"]
    selected_date = next((d for c, d in dates if any(p in c for p in priority)), dates[0][1] if dates else None)
    #print("Date: ", selected_date)

    #Yeah chatgpt did this one im sorry
    news_source = re.search(r"https?://(?:www\.)?([^.]+)\.[a-z]+",news_url)

    if news_source:
        news_source = news_source.group(1)
        #print(news_source)
    else:
        news_source = "couldnotfindsource"
        #print(news_source)

    final_output = selected_date + "_" + news_source + "_" + title
    print(final_output)

    #The pdf conversion below is working
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(news_url, wait_until="domcontentloaded")
        page.pdf(path=f"articles/{final_output}.pdf", format="A4")
        browser.close()



main()
#print("...program has finished running...")
#Concluding the timer and prints the total time it took to process
end_program = time.time()
total_time = end_program - start_program
print(f"total time taken to run -> {total_time}")



