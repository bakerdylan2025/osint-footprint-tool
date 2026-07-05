import sys
from googlesearch import search

# Define the major platforms you want to check for the person's name
MAJOR_SITES = [
    "linkedin.com/in",
    "github.com",
    "facebook.com",
    "twitter.com",
    "instagram.com",
    "reddit.com/user"
]

def scrape_name_records(first_name, last_name):
    full_name = f"{first_name} {last_name}"
    print(f"\n[*] Constructing targeted footprint scan for: {full_name}")
    print("[*] Filtering through major database and platform layers...")
    
    found_links = []
    
    # We construct a targeted search query using 'site:' operators
    # Example query format: "John Doe" (site:linkedin.com/in OR site:github.com OR site:facebook.com)
    site_filter = " OR ".join([f"site:{site}" for site in MAJOR_SITES])
    query = f'"{full_name}" ({site_filter})'
    
    try:
        # We programmatically fetch the top 20 raw search result matches safely
        # 'stop=20' limits the scraper depth to avoid anti-bot CAPTCHAs
        for url in search(query, num_results=20, sleep_interval=2):
            found_links.append(url)
            
        if found_links:
            print(f"\n[+] Identified matches for {full_name}:")
            print("-" * 50)
            for link in found_links:
                # Clean up and categorize the terminal output dynamically
                platform = "Unknown"
                for site in MAJOR_SITES:
                    if site.split("/")[0] in link:
                        platform = site.split(".")[0].upper()
                        break
                print(f" [{platform}] -> {link}")
            print("-" * 50)
        else:
            print(f"[-] No direct matches surfaced on major platforms for {full_name}.")
            
    except Exception as e:
        print(f"[-] Scraper routine ran into an issue: {e}")

if __name__ == "__main__":
    print("--- Custom Name Target Module ---")
    first = input("Enter Target First Name: ").strip()
    last = input("Enter Target Last Name: ").strip()
    
    if first and last:
        scrape_name_records(first, last)
    else:
        print("[-] First and last name parameters are required.")
