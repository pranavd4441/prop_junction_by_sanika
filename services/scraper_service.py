from scrapers.satbara_scraper import get_satbara_data


def fetch_property_data(village, survey_no):

    try:
        data = get_satbara_data(village, survey_no)

        if not data:
            return None

        return data

    except Exception as e:
        print("Scraper Error:", str(e))
        return None