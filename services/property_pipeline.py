# services/property_pipeline.py

from scrapers.services import run_712_scraper, run_pherphar_scraper
from ocr_engine.services import extract_ocr_data
from riskengine.services import analyze_property_risk
from reports.services import generate_risk_report
from properties.models import Property


def run_property_pipeline(data, user=None):

    district = data.get("district")
    taluka = data.get("taluka")
    village = data.get("village")
    survey_no = data.get("survey_no")
    start_year = data.get("start_year")
    end_year = data.get("end_year")
    person_name = data.get("person_name")

    # -------------------------------------
    # Step 1: Run 7/12 Scraper
    # -------------------------------------

    seven_twelve_pdf = run_712_scraper(
        district,
        taluka,
        village,
        survey_no
    )

    # -------------------------------------
    # Step 2: Run Pherphar Scraper
    # -------------------------------------

    pherphar_json = run_pherphar_scraper(
        district,
        taluka,
        village,
        survey_no,
        start_year,
        end_year,
        person_name
    )

    # -------------------------------------
    # Step 3: Save Property Record
    # -------------------------------------

    property_record = Property.objects.create(
        user=user,
        district=district,
        taluka=taluka,
        village=village,
        survey_no=survey_no,
        seven_twelve_pdf=seven_twelve_pdf,
        pherphar_json=pherphar_json
    )

    # -------------------------------------
    # Step 4: OCR Processing
    # -------------------------------------

    ocr_data = extract_ocr_data(seven_twelve_pdf)

    property_record.ocr_json = ocr_data
    property_record.save()

    # -------------------------------------
    # Step 5: Risk Analysis
    # -------------------------------------

    risk_result = analyze_property_risk(
        ocr_data,
        pherphar_json
    )

    # -------------------------------------
    # Step 6: Generate Risk Report
    # -------------------------------------

    report_pdf = generate_risk_report(
        property_record,
        risk_result
    )

    property_record.risk_report_pdf = report_pdf
    property_record.save()

    # -------------------------------------
    # Step 7: Return Response
    # -------------------------------------

    return {
        "property_id": property_record.id,
        "712_pdf": property_record.seven_twelve_pdf.url,
        "pherphar_data": pherphar_json,
        "ocr_data": ocr_data,
        "risk_result": risk_result,
        "risk_report": property_record.risk_report_pdf.url
    }