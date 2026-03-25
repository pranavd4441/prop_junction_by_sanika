def calculate_risk(structured_json):

    risk_score = 0
    risk_factors = []
    recommended_documents = {}

    # 1️⃣ Bank Loan Check
    other_rights = structured_json.get("other_rights_and_remarks", {})
    bank_entry = other_rights.get("bank_entry")

    if bank_entry:
        risk_score += 30
        factor = "Bank Loan Entry Present"
        risk_factors.append(factor)

        recommended_documents[factor] = [
            "No Objection Certificate (NOC) from Bank",
            "Loan Closure Certificate",
            "Updated 7/12 Extract (post loan removal)",
            "Encumbrance Certificate"
        ]

    # 2️⃣ Multiple Joint Owners Check
    accounts = structured_json.get("account_details", [])

    for account in accounts:
        holders = account.get("holders", [])
        if isinstance(holders, list) and len(holders) > 1:
            risk_score += 15
            factor = "Multiple Joint Owners"
            risk_factors.append(factor)

            recommended_documents[factor] = [
                "Consent Affidavit from All Co-Owners",
                "Registered Partition Deed / Release Deed",
                "Updated Mutation Entry"
            ]
            break

    # 3️⃣ Long Mutation History
    old_mutations = structured_json.get("old_mutation_entries", [])

    if isinstance(old_mutations, list) and len(old_mutations) > 5:
        risk_score += 10
        factor = "Long Mutation History"
        risk_factors.append(factor)

        recommended_documents[factor] = [
            "Complete Mutation Extract History",
            "Previous Sale Deeds",
            "Chain of Title Documents (Last 30 Years)"
        ]

    # Risk Level Classification
    if risk_score >= 70:
        risk_level = "High"
    elif risk_score >= 40:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "risk_factors": risk_factors,
        "recommended_documents": recommended_documents
    }