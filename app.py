from flask import Flask, render_template, request, flash, session
from datetime import timedelta
import pyodbc
import logging


logger = logging.getLogger(__name__)
logging.basicConfig(filename='flask.log', level=logging.INFO)


connection_string='DSN=MARK2012RO;UID=markro;PWD=mArkro_1243'

app = Flask(__name__)
app.secret_key = 'biblioteka50'
app.permanent_session_lifetime = timedelta(days=1)

MAX_RESULTS = 100

sigla_codes = {
'55':'ЦРБ ім. Героїв Небесної Сотні',
'51':'ПБ ім. Панаса Мирного',
'52':'ПБ ім. Самеда Вургуна',
'56':'ПБ № 138',
'85':'ПБ "Сузір\'я"',
'50':'ЦПРБ "Почайна"'}

departments = {
    'ab':'аб',
    'chz':'чз'
}



search_terms = [
    {"key":'author',
     "tag":"100a",
     'type':'text',
     'caption':'Автор'},
    {"key":'title',
     "tag":"245a",''
     'type':'text',
     'caption':'Назва'},
    {"key":'publisher',
     "tag":"260b",
     'type':'text',
     'caption':'Видавництво'},
    {"key":'publishing_year',
     "tag":"260c",
     'type':'number',
     'caption':'Рік видання'},
    {"key":'publishing_place',
     "tag":"260a",
     'type':'text',
     'caption':'Місце видання'},
    {"key":'keywords',
     "tag":"653a",
     'type':'text',
     'caption':'Ключові слова'}
]

display_result_terms = [
    {"key":'isbn',
     "tag":"020a",
     'type':'text',
     'caption':'ISBN'},
    {"key":'udk',
     "tag":"080a",
     'type':'text',
     'caption':'УДК'},
    {"key":'author',
     "tag":"100a",
     'type':'text',
     'caption':'Автор'},
    {"key":'title',
     "tag":"245a",''
     'type':'text',
     'caption':'Назва'},
    {"key":'title_addendum',
     "tag":"245b",''
     'type':'text',
     'caption':'Продовження назви'},
    {"key":'media_type',
     "tag":"245h",''
     'type':'text',
     'caption':'Продовження назви'},
    {"key":'publisher',
     "tag":"260b",
     #'type':'text',
     'caption':'Видавництво'},
    {"key":'publishing_year',
     "tag":"260c",
     #'type':'number',
     'caption':'Рік видання'},
    {"key":'publishing_place',
     "tag":"260a",
     #'type':'text',
     'caption':'Обсяг'},
    {"key":'volume',
     "tag":"300a",
     #'type':'text',
     'caption':'Місце видання'},
    {"key":'keywords',
     "tag":"653a",
     #'type':'text',
     'caption':'Ключові слова'}
]


query_search_books_p1 = f'''
    SELECT TOP {MAX_RESULTS} inv.DOC_ID,siglas.SHORTNAME,count(*) as QTY
    FROM DOC
    '''
query_search_books_p2_parametrized = '''
    inner JOIN IDX{0}X as t{0}x on doc.DOC_ID=t{0}x.DOC_ID
    inner JOIN IDX{0} as t{0} on t{0}.IDX_ID=t{0}x.IDX_ID and t{0}.TERM != ' <null>'
    '''
query_search_books_p3 = '''
    inner join INV on INV.DOC_ID = doc.DOC_ID
    left join siglas on INV.SIGLA_ID = siglas.ID
    where 1=1
    '''
query_search_books_p4_parametrized = "and lower(t{0}.TERM) like CONCAT('%', ?, '%')\n"
query_search_books_p5 = "group by inv.DOC_ID, siglas.SHORTNAME"

query_get_book_details_p1 = "SELECT DOC.DOC_ID as 'doc_id',"
query_get_book_details_p2_parametrized = "t{}.TERM as {},"
query_get_book_details_p3 = '''
    'stub'
    FROM DOC
    '''
query_get_book_details_p4_parametrized = '''
inner JOIN IDX{0}X as t{0}x on doc.DOC_ID=t{0}x.DOC_ID
inner JOIN IDX{0} as t{0} on t{0}.IDX_ID=t{0}x.IDX_ID and t{0}.TERM != ' <null>'
'''
query_get_book_details_p5 = "where doc.doc_id in "

def compose_search_books_query(search_params):
    query = query_search_books_p1

    for k, v in search_params.items():
        search_term_dic = list(filter(lambda x: x['key'] == k, search_terms))[0]
        query += query_search_books_p2_parametrized.format(search_term_dic['tag'])
    query += query_search_books_p3
    for k, v in search_params.items():
        search_term_dic = list(filter(lambda x: x['key'] == k, search_terms))[0]
        query += query_search_books_p4_parametrized.format(search_term_dic['tag'])
    query += query_search_books_p5
    return query

def compose_get_book_details_query(key,doc_ids):
    query= query_get_book_details_p1
    display_term_dic = list(filter(lambda x: x['key'] == key, display_result_terms))[0]
    query+= query_get_book_details_p2_parametrized.format(display_term_dic['tag'], display_term_dic['key'])
    query+= query_get_book_details_p3
    query+= query_get_book_details_p4_parametrized.format(display_term_dic["tag"])
    query+= query_get_book_details_p5
    query+= '(' + ', '.join([str(doc_id) for doc_id in doc_ids]) + ')'
    return query

def find_books(search_params):

    search_params = {k:v for k,v in search_params.items() if v}
    logger.info(f"Searching based on: {search_params}")

    with pyodbc.connect(connection_string) as conn:
        cursor = conn.cursor()
        query_search_books = compose_search_books_query(search_params)
        cursor.execute(query_search_books,list(search_params.values()))
        book_copies = cursor.fetchall()
        doc_ids = [x[0] for x in book_copies]

    return doc_ids, book_copies

def get_book_details(doc_ids):

    with pyodbc.connect(connection_string) as conn:
        cursor = conn.cursor()

        '''
        books_details = {"doc_id":
                            { 
                            "<key>":"<value>"
                            ...
                            "book_сopies":[{"sigla":"<value>",
                                            "lib_description":"<value>",
                                            "qty":"<value>"}]
                            }}
        '''
        book_details = {doc_id:{} for doc_id in doc_ids}

        for display_term_dic in display_result_terms:
            #заповнюємо пустими значеннями
            for k,v in book_details.items():
                v[display_term_dic["key"]]=""

            query_get_book_details = compose_get_book_details_query(display_term_dic["key"], doc_ids)
            cursor.execute(query_get_book_details)
            result = cursor.fetchall()

            if result:
                #якщо є 1 або більше строк
                for row in result:
                    if book_details[row[0]][display_term_dic["key"]]:
                        book_details[row[0]][display_term_dic["key"]] += '; ' + row[1]
                    else:
                        book_details[row[0]][display_term_dic["key"]] = row[1]
            else:
                #якщо пустий результат
                logger.warning(f"SQL returned empty for key: {display_term_dic["key"]}")
    return book_details

def merge_book_copies_into_details(book_details, book_copies):
    for k, v in book_details.items():
        v["book_copies"]=[]

    for book_copy_entry in book_copies:
        if book_copy_entry[0] in book_details:
            book_details[book_copy_entry[0]]["book_copies"].append({"sigla":book_copy_entry[1],"qty": book_copy_entry[2]})
        else:
            logger.error(f"WARNING. DOC_ID mismatch for doc_id = {book_copy_entry[0]}")

    #розшифровуємо сігли в назви бібл. та відділів
    for book in book_details.values():
        for book_copies in book["book_copies"]:
            lib_descr = sigla_codes[book_copies["sigla"][0:2]]
            if book_copies["sigla"][2:] in departments:
                lib_descr += f" - {departments[book_copies["sigla"][2:]]}"
            book_copies["lib_description"]=lib_descr


    return book_details

def transform_to_json(lst):
    return [
        {"doc_id": k} | v
        for k, v in lst.items()
    ]


@app.route("/", methods=["POST","GET"])
@app.route("/search", methods=["POST","GET"])
def main():
    if request.method == "POST":
        session.permanent = True
        action = request.form["action"]
        if action == "Очистити":
            session.clear()
            return render_template("search.html", search_terms=search_terms)
        elif action == "Шукати":

            logger.info(f"Ключі для пошуку:")
            for k,v in request.form.items():
                logger.info(f"{k}: {v}")

            search_params = {k:v for k, v in request.form.items() if k not in ('action',"_permanent" )}
            search_params = {k:v.lower() for k, v in search_params.items() if v}

            #update session with new search params
            for k,v in search_params.items():
                session[k] = v
            mark_for_popping = []
            for k,v in session.items():
                if k not in search_params and k!= "_permanent":
                    mark_for_popping.append(k)
            if mark_for_popping:
                for k in mark_for_popping:
                    session.pop(k,None)


            doc_ids, book_copies = find_books(search_params)

            if not doc_ids:
                flash("За даним запитом книжок в електронному каталозі не знайдено.", category="warning")
                return render_template("search.html", search_terms=search_terms)

            book_details = get_book_details(doc_ids)

            book_details = merge_book_copies_into_details(book_details,book_copies)

            book_details_list = transform_to_json(book_details)

            flash(f"Знайдено {len(book_details_list)} карток:", category="info")
            return render_template("results.html", book_details_list=book_details_list)
    else:
        #logger.info(f"Search fields to display:\n{search_terms}")
        return render_template("search.html", search_terms=search_terms)


if __name__ == "__main__":
    app.run(host = "0.0.0.0", debug=True, port = 5001)


'''
TODO list

Important
...

Backlog
* multi page
* upload to git

Done
* parameters retention in session
* flashing
* process empty search result
* sigla description
'''