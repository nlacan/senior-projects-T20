import requests
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urljoin

#website URL to scrape for the UNR engineering study abroad programs
url = "https://www.unr.edu/engineering/student-resources/exchanges"

#creates a session to maintain cookies
session = requests.Session()

response = session.get(url, timeout=30)
response.raise_for_status()

#displays information about the response
print("status code:", response.status_code)
print(final_url := response.url)
print("cookies:", list(session.cookies.keys()))

soup = BeautifulSoup(response.content, "html.parser")

#saves the website html so we can inspect it later
with open("engineering_programs.html", "w", encoding="utf-8") as file:
    file.write(response.text)

print("Tables", len(soup.find_all("table")))
print("Links", len(soup.find_all("a")))

#stores all the programs we collect
programs = []

#sections of the website that contain study abroad programs
sections = {
    "Academic year or semester exchanges": "Semester or Academic Year",
    "Summer study and research opportunities": "Summer"
}

#loops through each section of the website
for section_name, term in sections.items():
    section = None

    #finds the heading for each section
    for heading in soup.find_all("h2"):
        if section_name.lower() in heading.get_text(" ", strip=True).lower():
            section = heading
            break

    #skips the section if it was not found
    if section is None:
        print("Section not found:", section_name)
        continue

    #gets all the program links underneath the heading
    for element in section.find_all_next(["h2", "a"]):

        #stops when it reaches another section
        if element.name == "h2":
            break

        #gets the name and link of the program
        name = element.get_text(" ", strip=True)
        link = element.get("href")

        if not name or not link:
            continue

        #separates the country from the destination
        parts = re.split(r"\s*[—–]\s*", name, maxsplit=1)

        if len(parts) != 2:
            continue

        country = parts[0].strip()
        destination = parts[1].strip()

        #removes unnecessary text from the country
        country = country.removeprefix("Summer in ")

        #gets the city from the destination
        city = destination.split("(")[0].strip()

        #some destinations list a university instead of a city
        if not city or city == "Dankook":
            city = None

        #gets the full URL of the program
        program_url = urljoin(response.url, link)

        #gets the location of the program
        location = f"{city}, {country}" if city else country

        #creates a small overview depending on the type of program
        if term == "Summer":
            overview = (
                f"A summer study or research opportunity "
                f"for engineering students in {location}."
            )
        else:
            overview = (
                f"An engineering exchange program in {location} "
                f"for a semester or academic year."
            )

        #stores the wanted data for each program
        program_data = {
            "name": name,
            "overview": overview,
            "country": country,
            "city": city,
            "majors": ["Engineering"],
            "term": term,
            "cost": None,
            "scholarships": [],
            "budget": [],
            "url": program_url
        }

        #adds each program to the list of programs
        programs.append(program_data)

        print("Collected:", name)

#checks if any programs were found
if not programs:
    raise ValueError("No programs found.")

#saves it to a json file for React
with open("engineering_programs.json", "w", encoding="utf-8") as file:
    json.dump(programs, file, indent=4, ensure_ascii=False)

print("total programs scraped:", len(programs))