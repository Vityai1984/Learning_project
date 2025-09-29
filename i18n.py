# i18n.py
# Translations and language helper (EN/DE)

translations = {
    "en": {
        "language_prompt": "Please choose language (1) English / (2) Deutsch [default: English]: ",
        "language_set_en": "Language set to English.",
        "language_set_de": "Language set to Deutsch.",
        "menu_title": "=== Movie Search Application ===",
        "menu_options": "\n1) Search by keyword (title & description)\n2) Search by genre\n3) Search by year (single or range)\n4) Show min & max release year\n5) Show all genres\n6) Show popular searches (top 5)\n7) Show last unique searches (5)\n8) Exit",
        "choose_option": "Choose an option: ",
        "enter_keyword": "Enter a keyword (searches title AND description): ",
        "enter_genre": "Enter genre (or part): ",
        "enter_year_from": "Enter year FROM (or press Enter for min): ",
        "enter_year_to": "Enter year TO (or press Enter for max): ",
        "year_range": "Year range in DB: {min_y} - {max_y}",
        "available_genres": "Available genres: {genres}",
        "show_more": "Show next 10 results? (y/n): ",
        "no_results": "No results found.",
        "invalid_choice": "Invalid choice, please try again.",
        "goodbye": "Goodbye!",
        "mongo_ok": "Logs successfully written to MongoDB.",
        "mongo_fail": "Could not write logs to MongoDB; written to local logs.json fallback.",
        "mongo_status_ok": "MongoDB connection OK.",
        "mongo_status_fail": "MongoDB not reachable."
    },
    "de": {
        "language_prompt": "Bitte wählen Sie die Sprache (1) English / (2) Deutsch [Standard: English]: ",
        "language_set_en": "Sprache eingestellt auf Englisch.",
        "language_set_de": "Sprache eingestellt auf Deutsch.",
        "menu_title": "=== Film-Suchanwendung ===",
        "menu_options": "\n1) Suche nach Stichwort (Titel & Beschreibung)\n2) Suche nach Genre\n3) Suche nach Jahr (Einzeljahr oder Bereich)\n4) Zeige min. & max. Erscheinungsjahr\n5) Zeige alle Genres\n6) Zeige beliebte Suchanfragen (Top 5)\n7) Zeige letzte eindeutige Suchanfragen (5)\n8) Beenden",
        "choose_option": "Wählen Sie eine Option: ",
        "enter_keyword": "Geben Sie ein Stichwort ein (sucht Titel UND Beschreibung): ",
        "enter_genre": "Geben Sie ein Genre ein (oder Teil): ",
        "enter_year_from": "Geben Sie Jahr VON ein (oder Enter für min): ",
        "enter_year_to": "Geben Sie Jahr BIS ein (oder Enter für max): ",
        "year_range": "Jahresbereich in DB: {min_y} - {max_y}",
        "available_genres": "Verfügbare Genres: {genres}",
        "show_more": "Nächste 10 Ergebnisse anzeigen? (y/n): ",
        "no_results": "Keine Ergebnisse gefunden.",
        "invalid_choice": "Ungültige Auswahl, bitte erneut versuchen.",
        "goodbye": "Auf Wiedersehen!",
        "mongo_ok": "Protokolle erfolgreich in MongoDB geschrieben.",
        "mongo_fail": "Konnte Protokolle nicht in MongoDB schreiben; in lokale logs.json Datei geschrieben.",
        "mongo_status_ok": "MongoDB Verbindung OK.",
        "mongo_status_fail": "MongoDB nicht erreichbar."
    }
}

LANG = "en"

def choose_language():
    """Ask user to choose language. Defaults to English."""
    global LANG
    try:
        choice = input(translations['en']['language_prompt']).strip()
    except Exception:
        choice = ""
    if choice == "2":
        LANG = "de"
        print(translations['de']['language_set_de'])
    else:
        LANG = "en"
        print(translations['en']['language_set_en'])

def t(key: str, **kwargs) -> str:
    """Translate by key for current LANG. Supports format kwargs."""
    text = translations.get(LANG, translations['en']).get(key, key)
    try:
        return text.format(**kwargs)
    except Exception:
        return text
