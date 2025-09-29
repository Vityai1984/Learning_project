# main_menu.py
from i18n import choose_language, t
from db_connector import DBConnector
from log_writer import write_log, check_mongo_connection
from log_stats import top_searches, last_unique_searches

try:
    from tabulate import tabulate
    has_tabulate = True
except Exception:
    has_tabulate = False

def _format_rows(rows):
    if not rows:
        return ''
    if has_tabulate:
        headers = rows[0].keys()
        table = [list(r.values()) for r in rows]
        return tabulate(table, headers=headers, tablefmt='grid')
    else:
        out = []
        for r in rows:
            out.append(' | '.join(f"{k}: {v}" for k,v in r.items()))
        return '\n'.join(out)

def _input_int(prompt, default=None):
    try:
        v = input(prompt)
    except Exception:
        return default
    if v.strip() == '':
        return default
    try:
        return int(v)
    except Exception:
        return default

def main_menu():
    choose_language()
    db = DBConnector()
    mongo_ok = check_mongo_connection()
    print(t('mongo_status_ok') if mongo_ok else t('mongo_status_fail'))

    print(t('menu_title'))
    while True:
        print(t('menu_options'))
        try:
            choice = input(t('choose_option')).strip()
        except Exception:
            choice = '8'
        if choice == '1':
            kw = input(t('enter_keyword')).strip()
            total_count = db.count_by_keyword(kw)
            total_shown, offset = 0, 0
            while True:
                rows = db.search_by_keyword(kw, limit=10, offset=offset)
                if not rows:
                    if total_shown == 0:
                        print(t('no_results'))
                    break
                print(_format_rows(rows))
                total_shown += len(rows)
                offset += 10
                cont = input(t('show_more')).strip().lower()
                if cont != 'y':
                    break
            wrote = write_log('keyword', {'keyword': kw}, total_count)
            print(t('mongo_ok') if wrote else t('mongo_fail'))
        elif choice == '2':
            genres = db.get_genres()
            if genres:
                print(t('available_genres', genres=', '.join(genres)))
            genre = input(t('enter_genre')).strip()
            total_count = db.count_by_genre(genre)
            total_shown, offset = 0, 0
            while True:
                rows = db.search_by_genre(genre, limit=10, offset=offset)
                if not rows:
                    if total_shown == 0:
                        print(t('no_results'))
                    break
                print(_format_rows(rows))
                total_shown += len(rows)
                offset += 10
                cont = input(t('show_more')).strip().lower()
                if cont != 'y':
                    break
            wrote = write_log('genre', {'genre': genre}, total_count)
            print(t('mongo_ok') if wrote else t('mongo_fail'))
        elif choice == '3':
            min_y, max_y = db.get_year_range()
            years_list = db.get_all_years() or []
            if min_y is not None and max_y is not None:
                print(t('year_range', min_y=min_y, max_y=max_y))
            if years_list:
                print('Years present in DB:', ', '.join(str(y) for y in years_list))
            yf = _input_int(t('enter_year_from'), default=min_y or 0)
            yt = _input_int(t('enter_year_to'), default=max_y or 9999)
            if yf is None: yf = min_y or 0
            if yt is None: yt = max_y or 9999
            if yf > yt:
                print(t('invalid_choice'))
                continue
            total_count = db.count_by_year_range(yf, yt)
            total_shown, offset = 0, 0
            while True:
                rows = db.search_by_year_range(yf, yt, limit=10, offset=offset)
                if not rows:
                    if total_shown == 0:
                        print(t('no_results'))
                    break
                print(_format_rows(rows))
                total_shown += len(rows)
                offset += 10
                cont = input(t('show_more')).strip().lower()
                if cont != 'y':
                    break
            wrote = write_log('year_range', {'year_from': yf, 'year_to': yt}, total_count)
            print(t('mongo_ok') if wrote else t('mongo_fail'))
        elif choice == '4':
            min_y, max_y = db.get_year_range()
            print('Min year:', min_y, 'Max year:', max_y)
        elif choice == '5':
            genres = db.get_genres()
            print(t('available_genres', genres=', '.join(genres)) if genres else t('no_results'))
        elif choice == '6':
            stats = top_searches(5)
            print('Top searches:')
            print(stats)
        elif choice == '7':
            last = last_unique_searches(5)
            print('Last unique searches:')
            print(last)
        elif choice == '8':
            print(t('goodbye'))
            break
        else:
            print(t('invalid_choice'))
