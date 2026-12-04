import re
import requests
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urljoin

#website URL to scrape for the Unr study aboard programs 
url = "https://usac.edu/money-matters/program-fees"

#creates a session to maintainc cookies
session = requests.Session()

response = session.get(url,timeout=30)
response.raise_for_status()  # Raise an exception for HTTP errors

#displays informatioin about the response
print("status code:", response.status_code)
print(final_url := response.url)
print("cookies:", list(session.cookies.keys()))

soup = BeautifulSoup(response.content, "html.parser")
#i have it save the website html sowe can inspectr and look at later in case its not something we want
with open("programs.html", "w", encoding="utf-8") as file:
    file.write(response.text)

print("Tables", len(soup.find_all("table")))
print("Links", len(soup.find_all("a")))

#gets all the tables from the website
tables = soup.find_all("table")
#selects the second table for the 2027-28 academic year
table = tables[1]
rows = table.find_all("tr")
programs = []
country = ""
print("Total rows:", len(rows))
for row in rows:
    columns = row.find_all(["td", "th"])
    print("Columns:", len(columns))
    print([column.get_text(" ", strip=True) for column in columns])
    print("Links:", len(row.find_all("a")))
#basically loops through each row in the table and gets the data we want from it, then stores it in a list of dictionaries
for row in rows:
    columns = row.find_all(["td", "th"])
    if len(columns) == 3:
        country_text = columns[0].get_text(strip=True)
            
        if country_text:
            country = country_text

        program_columns = columns[1]
        fees = columns[2].get_text(" ", strip=True)

    elif len(columns) ==2:
        program_columns = columns[0]
        fees = columns[1].get_text(" ", strip=True)
    else:
        continue  # Skip rows that don't match the expected structure
    name = program_columns.get_text(" ", strip=True)
    if not name or not country:
        continue  # Skip rows with missing name or country
    link= program_columns.find("a", href=True)
    if link is None:
        continue  # Skip rows without a link

    program_url =urljoin(response.url, link['href'])
    matches= re.findall(r"(Semester|Summer|January|Trimester)\s*:\s*\$\s*([\d,.]+)", fees, re.IGNORECASE)

    for term, price in matches:
        if not re.fullmatch(r"\d+|\d{1,3}(,\d{3})+", price):
            print("check price:", name,price)
            continue  # Skip invalid price formats
        cost = int(price.replace(",", ""))
        
    #adds each program to the list of programs
        program_data = {
            "name": name,
            "country": country,
            "term": term + " 2027-28",
            "cost": cost,
            "scholarships": [],
            "budget": [],
            "url": program_url
        }
        programs.append(program_data)
if not programs:
    raise ValueError("No programs found. ")
#saves it to a json file cause i remeber daniel talking about needing to do this and save it for react I think
with open("programs.json", "w", encoding="utf-8") as file:
    json.dump(programs, file, indent=4, ensure_ascii=False)
print("total programs scraped:", len(programs))
