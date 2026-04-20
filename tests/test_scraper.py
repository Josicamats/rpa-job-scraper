from bots.job_scraper import scrapear_ofertas

ofertas = scrapear_ofertas("python")
for o in ofertas:
    print(o)