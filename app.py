
from flask import Flask, render_template, jsonify, request
import pandas as pd
import os

# ============================================
# MALAYALAM CALENDAR 2027
# COMPLETE FLASK APPLICATION
# ============================================

# PROJECT PATHS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

CSV_PATH = os.path.join(
    BASE_DIR,
    "calendar_2027.csv"
)

# ============================================
# FLASK CONFIGURATION
# ============================================

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR
)

# ============================================
# ENGLISH TO MALAYALAM SEARCH ALIASES
# ============================================

SEARCH_ALIASES = {

    # Festivals
    "onam": ["ഓണം", "ഒന്നാം ഓണം", "തിരുവോണം", "മൂന്നാം ഓണം", "നാലാം ഓണം"],
    "vishu": ["വിഷു"],
    "thiruvonam": ["തിരുവോണം"],
    "first onam": ["ഒന്നാം ഓണം"],
    "mahanavami": ["മഹാനവമി"],
    "vijayadashami": ["വിജയദശമി", "വിദ്യാരംഭം"],
    "vidyarambham": ["വിദ്യാരംഭം"],
    "deepavali": ["ദീപാവലി"],
    "diwali": ["ദീപാവലി"],
    "christmas": ["ക്രിസ്മസ്"],
    "easter": ["ഈസ്റ്റർ"],
    "shivaratri": ["മഹാശിവരാത്രി"],
    "mahashivaratri": ["മഹാശിവരാത്രി"],
    "republic day": ["റിപ്പബ്ലിക് ദിനം"],
    "independence day": ["സ്വാതന്ത്ര്യദിനം"],
    "gandhi jayanti": ["ഗാന്ധി ജയന്തി"],
    "kerala piravi": ["കേരളപ്പിറവി"],
    "bakrid": ["ബക്രീദ്"],
    "eid": ["ഈദുൽ ഫിത്ർ", "ബക്രീദ്"],
    "ramzan": ["റംസാൻ"],
    "muharram": ["മുഹറം"],
    "makaravilakku": ["മകരവിളക്ക്"],
    "makara sankranti": ["മകരസംക്രാന്തി"],
    "pongal": ["പൊങ്കൽ"],
    "krishna jayanthi": ["ശ്രീകൃഷ്ണ ജയന്തി", "അഷ്ടമി രോഹിണി"],
    "ayyankali jayanthi": ["അയ്യങ്കാളി ജയന്തി"],
    "sree narayana guru": ["ശ്രീനാരായണ ഗുരു ജയന്തി"],
    "thiruvathira": ["തിരുവാതിര"],
    "attukal pongala": ["ആറ്റുകാൽ പൊങ്കാല"],

    # Malayalam Months
    "chingam": ["ചിങ്ങം"],
    "kanni": ["കന്നി"],
    "thulam": ["തുലാം"],
    "vrischikam": ["വൃശ്ചികം"],
    "dhanu": ["ധനു"],
    "makaram": ["മകരം"],
    "kumbham": ["കുംഭം"],
    "meenam": ["മീനം"],
    "medam": ["മേടം"],
    "edavam": ["ഇടവം"],
    "mithunam": ["മിഥുനം"],
    "karkidakam": ["കർക്കടകം"]

}

# ============================================
# LOAD CSV DATA
# ============================================

def load_calendar_data():

    try:

        print("\nLoading Calendar CSV...")

        if not os.path.exists(CSV_PATH):

            raise FileNotFoundError(
                f"CSV file not found: {CSV_PATH}"
            )

        data = pd.read_csv(
            CSV_PATH,
            encoding="utf-8-sig"
        )

        # Clean column names
        data.columns = (
            data.columns.astype(str).str.strip()
        )

        required_columns = [
            "English_Date",
            "Malayalam_Day",
            "Malayalam_Month",
            "Malayalam_Date",
            "Festival_or_Event",
            "Is_Holiday"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in data.columns
        ]

        if missing_columns:

            raise ValueError(
                f"Missing columns: {missing_columns}"
            )

        # Convert dates
        data["English_Date"] = pd.to_datetime(
            data["English_Date"],
            errors="coerce"
        )

        # Remove invalid dates
        data = data.dropna(
            subset=["English_Date"]
        ).copy()

        # Keep only 2027
        data = data[
            data["English_Date"].dt.year == 2027
        ].copy()

        # Replace missing values
        data = data.fillna("")

        # Remove extra spaces in text columns
        text_columns = [
            "Malayalam_Day",
            "Malayalam_Month",
            "Festival_or_Event",
            "Is_Holiday"
        ]

        for column in text_columns:

            data[column] = (
                data[column].astype(str).str.strip()
            )

        # Sort dates
        data = data.sort_values(
            "English_Date"
        ).reset_index(drop=True)

        print("CSV Loaded Successfully!")
        print("Total Records:", len(data))

        return data

    except Exception as error:

        print("\nCSV Loading Error:", error)

        return pd.DataFrame()


df = load_calendar_data()

# ============================================
# COMMON JSON CONVERSION
# ============================================

def prepare_json(data):

    result = data.copy()

    result["English_Date"] = (
        result["English_Date"].dt.strftime("%Y-%m-%d")
    )

    return result.to_dict(orient="records")


# ============================================
# PROJECT FILE CHECK
# ============================================

print("\nPROJECT FILE CHECK")
print("=" * 45)

print("Project Folder:", BASE_DIR)
print("CSV Path:", CSV_PATH)
print("CSV Exists:", os.path.exists(CSV_PATH))

print(
    "HTML Exists:",
    os.path.exists(
        os.path.join(TEMPLATE_DIR, "index.html")
    )
)

print(
    "CSS Exists:",
    os.path.exists(
        os.path.join(STATIC_DIR, "style.css")
    )
)

print("=" * 45)


# ============================================
# HOME PAGE
# ============================================

@app.route("/")
def home():

    return render_template("index.html")


# ============================================
# MONTHLY CALENDAR API
# ============================================

@app.route("/api/calendar/<int:year>/<int:month>")
def get_calendar(year, month):

    if year != 2027 or month < 1 or month > 12:

        return jsonify({
            "error": "Invalid year or month"
        }), 400

    if df.empty:

        return jsonify({
            "error": "Calendar data not available"
        }), 500

    month_data = df[
        (df["English_Date"].dt.year == year) &
        (df["English_Date"].dt.month == month)
    ].copy()

    return jsonify(
        prepare_json(month_data)
    )


# ============================================
# FESTIVAL API
# ============================================

@app.route("/api/festivals")
def get_festivals():

    if df.empty:
        return jsonify([])

    festivals = df[
        df["Festival_or_Event"].astype(str).str.strip() != ""
    ].copy()

    return jsonify(
        prepare_json(festivals)
    )


# ============================================
# HOLIDAY API
# ============================================

@app.route("/api/holidays")
def get_holidays():

    if df.empty:
        return jsonify([])

    holidays = df[
        df["Is_Holiday"]
        .astype(str)
        .str.strip()
        .str.lower() == "yes"
    ].copy()

    return jsonify(
        prepare_json(holidays)
    )


# ============================================
# CALENDAR STATISTICS API
# ============================================

@app.route("/api/info")
def calendar_info():

    if df.empty:

        return jsonify({
            "year": 2027,
            "total_days": 0,
            "total_festivals": 0,
            "total_holidays": 0
        })

    return jsonify({

        "year": 2027,

        "total_days": int(len(df)),

        "total_festivals": int(
            df["Festival_or_Event"]
            .astype(str)
            .str.strip()
            .ne("")
            .sum()
        ),

        "total_holidays": int(
            df["Is_Holiday"]
            .astype(str)
            .str.strip()
            .str.lower()
            .eq("yes")
            .sum()
        )

    })


# ============================================
# BILINGUAL SEARCH API
# ENGLISH + MALAYALAM
# ============================================

@app.route("/api/search")
def search_calendar():

    keyword = request.args.get(
        "q", ""
    ).strip()

    if not keyword:

        return jsonify({
            "error": "Please enter a search keyword"
        }), 400

    if df.empty:
        return jsonify([])

    keyword_lower = keyword.casefold()

    # Search aliases
    search_terms = [
        keyword_lower
    ]

    if keyword_lower in SEARCH_ALIASES:

        search_terms.extend(
            SEARCH_ALIASES[keyword_lower]
        )

    # Columns to search
    search_columns = [
        "Festival_or_Event",
        "Malayalam_Month",
        "Malayalam_Day",
        "English_Month",
        "English_Day",
        "Holiday_or_Event_Type"
    ]

    mask = pd.Series(
        False,
        index=df.index
    )

    # Search every column
    for column in search_columns:

        if column not in df.columns:
            continue

        column_data = (
            df[column].astype(str).str.casefold()
        )

        for term in search_terms:

            mask |= column_data.str.contains(
                str(term).casefold(),
                regex=False,
                na=False
            )

    results = df[mask].copy()

    return jsonify(
        prepare_json(results)
    )


# ============================================
# HEALTH CHECK API
# ============================================

@app.route("/api/status")
def status():

    return jsonify({

        "application": "Malayalam Calendar 2027",

        "status": "Running",

        "csv_loaded": not df.empty,

        "total_records": int(len(df)),

        "csv_exists": os.path.exists(CSV_PATH),

        "template_exists": os.path.exists(
            os.path.join(TEMPLATE_DIR, "index.html")
        ),

        "css_exists": os.path.exists(
            os.path.join(STATIC_DIR, "style.css")
        )

    })


# ============================================
# ERROR HANDLING
# ============================================

@app.errorhandler(404)
def page_not_found(error):

    return jsonify({
        "error": "Page not found"
    }), 404


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({
        "error": "Internal server error"
    }), 500


# ============================================
# RUN APPLICATION
# ============================================

if __name__ == "__main__":

    print("\n")
    print("=" * 50)
    print("       MALAYALAM CALENDAR 2027")
    print("=" * 50)

    print(
        "CSV Status:",
        "Loaded" if not df.empty else "Not Loaded"
    )

    print("Total Records:", len(df))

    print("Website: http://127.0.0.1:5000")

    print("=" * 50)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
